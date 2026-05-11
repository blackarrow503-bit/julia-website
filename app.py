from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'change-this-secret-key-in-production-xK9mP2vQ7nL5'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///juwa.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    username     = db.Column(db.String(80), unique=True, nullable=False)
    email        = db.Column(db.String(120), unique=True, nullable=False)
    password     = db.Column(db.String(200), nullable=False)
    phone        = db.Column(db.String(20))
    balance      = db.Column(db.Float, default=0.0)
    is_admin     = db.Column(db.Boolean, default=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    is_active    = db.Column(db.Boolean, default=True)

class Transaction(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type         = db.Column(db.String(20))
    amount       = db.Column(db.Float, nullable=False)
    status       = db.Column(db.String(20), default='pending')
    method       = db.Column(db.String(50))
    note         = db.Column(db.String(200))
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    user         = db.relationship('User', backref='transactions')

class Game(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(100), nullable=False)
    image_url    = db.Column(db.String(300))
    description  = db.Column(db.String(300))
    player_link  = db.Column(db.String(300))
    color        = db.Column(db.String(20), default='#00ff87')
    is_active    = db.Column(db.Boolean, default=True)

class Promotion(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text)
    bonus_pct    = db.Column(db.Integer, default=0)
    bonus_label  = db.Column(db.String(50))
    is_active    = db.Column(db.Boolean, default=True)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)


class BingoSession(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    picked       = db.Column(db.String(30))   # "5,22,38,51,67"
    win_level    = db.Column(db.Integer)       # 2,3,4,5 numbers to match
    entry_amount = db.Column(db.Float, default=0)
    win_amount   = db.Column(db.Float, default=0)
    matched      = db.Column(db.Integer, default=0)
    status       = db.Column(db.String(20), default='playing')  # playing/won/lost
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    user         = db.relationship('User', backref='bingo_sessions')

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def home():
    games  = Game.query.filter_by(is_active=True).all()
    promos = Promotion.query.filter_by(is_active=True).limit(4).all()
    return render_template('home.html', games=games, promos=promos)

@app.route('/promotions')
def promotions():
    promos = Promotion.query.filter_by(is_active=True).all()
    return render_template('promotions.html', promos=promos)

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/bingo')
def bingo():
    return render_template('bingo.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip()
        password = request.form['password']
        phone    = request.form.get('phone', '').strip()
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return redirect(url_for('signup'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('signup'))
        user = User(username=username, email=email,
                    password=generate_password_hash(password), phone=phone)
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id']  = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session['user_id'])
    txns = Transaction.query.filter_by(user_id=user.id).order_by(Transaction.created_at.desc()).limit(10).all()
    return render_template('dashboard.html', user=user, txns=txns)

@app.route('/deposit', methods=['GET', 'POST'])
@login_required
def deposit():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        method = request.form['method']
        if amount < 5:
            flash('Minimum deposit is $5.', 'warning')
            return redirect(url_for('deposit'))
        txn = Transaction(user_id=session['user_id'], type='deposit', amount=amount, method=method)
        db.session.add(txn)
        db.session.commit()
        flash(f'Deposit request of ${amount:.2f} submitted!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('deposit.html')

@app.route('/withdraw', methods=['GET', 'POST'])
@login_required
def withdraw():
    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        amount    = float(request.form['amount'])
        game_user = request.form['game_username']
        method    = request.form['method']
        if amount < 30:
            flash('Minimum withdrawal is $30.', 'warning')
            return redirect(url_for('withdraw'))
        if amount > user.balance:
            flash('Insufficient balance.', 'danger')
            return redirect(url_for('withdraw'))
        txn = Transaction(user_id=session['user_id'], type='withdraw',
                          amount=amount, method=method,
                          note=f'Game username: {game_user}')
        db.session.add(txn)
        db.session.commit()
        flash(f'Withdrawal of ${amount:.2f} submitted!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('withdraw.html', user=user)


@app.route('/bingo/start', methods=['POST'])
def bingo_start():
    import json
    data       = request.get_json()
    picks      = data.get('picks', [])
    win_level  = int(data.get('win_level', 2))
    entry_amt  = float(data.get('entry', 0))

    user_id = session.get('user_id')
    user    = User.query.get(user_id) if user_id else None

    if user and entry_amt > 0:
        if user.balance < entry_amt:
            return {'ok': False, 'msg': 'Insufficient balance'}
        user.balance -= entry_amt

    payouts = {2: 2, 3: 5, 4: 15, 5: 50}
    win_possible = round(entry_amt * payouts.get(win_level, 2), 2)

    sess = BingoSession(
        user_id      = user_id,
        picked       = ','.join(map(str, picks)),
        win_level    = win_level,
        entry_amount = entry_amt,
        win_amount   = win_possible,
        status       = 'playing'
    )
    db.session.add(sess)
    db.session.commit()
    return {'ok': True, 'session_id': sess.id, 'win_possible': win_possible}

@app.route('/bingo/win', methods=['POST'])
def bingo_win():
    import json
    data       = request.get_json()
    session_id = data.get('session_id')
    matched    = int(data.get('matched', 0))

    if not session_id:
        return {'ok': False}

    game = BingoSession.query.get(session_id)
    if not game or game.status != 'playing':
        return {'ok': False, 'msg': 'Invalid session'}

    game.matched = matched
    if matched >= game.win_level:
        game.status = 'won'
        if game.user_id and game.win_amount > 0:
            user = User.query.get(game.user_id)
            if user:
                user.balance += game.win_amount
                db.session.commit()
                return {'ok': True, 'won': True, 'credited': game.win_amount}
    else:
        game.status = 'lost'
    db.session.commit()
    return {'ok': True, 'won': game.status == 'won'}

@app.route('/admin')
@admin_required
def admin():
    users   = User.query.all()
    txns    = Transaction.query.order_by(Transaction.created_at.desc()).all()
    games   = Game.query.all()
    promos  = Promotion.query.all()
    pending = Transaction.query.filter_by(status='pending').count()
    return render_template('admin.html', users=users, txns=txns,
                           games=games, promos=promos, pending=pending)

@app.route('/admin/transaction/<int:txn_id>/<action>')
@admin_required
def manage_transaction(txn_id, action):
    txn  = Transaction.query.get_or_404(txn_id)
    user = User.query.get(txn.user_id)
    if action == 'approve' and txn.status == 'pending':
        txn.status = 'approved'
        if txn.type == 'deposit':   user.balance += txn.amount
        elif txn.type == 'withdraw': user.balance -= txn.amount
        flash(f'Transaction #{txn_id} approved.', 'success')
    elif action == 'reject' and txn.status == 'pending':
        txn.status = 'rejected'
        flash(f'Transaction #{txn_id} rejected.', 'warning')
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/admin/add_game', methods=['POST'])
@admin_required
def add_game():
    game = Game(
        name=request.form['name'],
        image_url=request.form.get('image_url', ''),
        description=request.form.get('description', ''),
        player_link=request.form.get('player_link', ''),
        color=request.form.get('color', '#00ff87')
    )
    db.session.add(game)
    db.session.commit()
    flash('Game added!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/add_promo', methods=['POST'])
@admin_required
def add_promo():
    promo = Promotion(
        title=request.form['title'],
        description=request.form.get('description', ''),
        bonus_pct=int(request.form.get('bonus_pct', 0)),
        bonus_label=request.form.get('bonus_label', '')
    )
    db.session.add(promo)
    db.session.commit()
    flash('Promotion added!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/user/<int:user_id>/toggle')
@admin_required
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    flash(f'User {user.username} {"activated" if user.is_active else "deactivated"}.', 'info')
    return redirect(url_for('admin'))

def seed_data():
    if User.query.count() == 0:
        admin = User(username='admin', email='admin@juliajoseph.com',
                     password=generate_password_hash('admin123'), is_admin=True)
        db.session.add(admin)

    if Game.query.count() == 0:
        games = [
            Game(name='Juwa',         image_url='https://i.imgur.com/8Km9tLL.png',  description='Classic fish & slots',  player_link='https://dl.juwa777.com/',              color='#ff6b35'),
            Game(name='Fire Kirin',   image_url='https://i.imgur.com/ZkQp3Lm.png',  description='Fire-themed jackpots',  player_link='https://firekirin.xyz:8580/index.html', color='#ff4444'),
            Game(name='Orion Stars',  image_url='https://i.imgur.com/9oQH4vT.png',  description='Star-powered sweeps',   player_link='https://orionstars.vip/',              color='#7c4dff'),
            Game(name='Game Vault',   image_url='https://i.imgur.com/sVhLkTZ.png',  description='Vault of big wins',     player_link='https://gamevault999.com/',             color='#ffd700'),
            Game(name='Milky Way',    image_url='https://i.imgur.com/Ym2vKQn.png',  description='Galaxy jackpots',       player_link='https://milkywayapp.xyz/',              color='#00b0ff'),
            Game(name='Ultra Panda',  image_url='https://i.imgur.com/2bYT5jA.png',  description='Panda sweepstakes',     player_link='https://ultrapanda.mobi/',              color='#00e676'),
            Game(name='River Sweeps', image_url='https://i.imgur.com/WzK5xNb.png',  description='River of rewards',      player_link='https://riversweeps.org/',              color='#00ccff'),
            Game(name='Vegas X',      image_url='https://i.imgur.com/QX5mN7P.png',  description='Vegas-style casino',    player_link='https://vegasx.org/',                  color='#ff80ab'),
            Game(name='Panda Master', image_url='https://i.imgur.com/JkVkxzb.png',  description='Master the reels',      player_link='https://pandamaster.vip/',              color='#69f0ae'),
            Game(name='Vpower',       image_url='https://i.imgur.com/bNkQTFZ.png',  description='Power up your wins',    player_link='https://vpower777.com/',                color='#ffab40'),
            Game(name='Blue Dragon',  image_url='https://i.imgur.com/cRkJm2P.png',  description='Dragon-powered slots',  player_link='https://bluedragon555.com/',            color='#448aff'),
            Game(name='Cash Machine', image_url='https://i.imgur.com/mLpX3Qb.png',  description='Pure cash sweeps',      player_link='https://cashmachine777.com/',           color='#b2ff59'),
        ]
        db.session.add_all(games)

    if Promotion.query.count() == 0:
        promos = [
            Promotion(title='1st Deposit Bonus',  description='Get a massive 40% bonus on your very first deposit. The bigger you load, the bigger your reward!', bonus_pct=40, bonus_label='FIRST DEPOSIT'),
            Promotion(title='2nd Deposit Bonus',  description='Earn a flat $5 cash bonus on your second deposit. Keep the momentum going!', bonus_pct=0, bonus_label='$5 CASH BONUS'),
            Promotion(title='3rd Deposit Bonus',  description='Receive $10 in Free Spins credited to your account on your third deposit. Spin on us!', bonus_pct=0, bonus_label='$10 FREE SPINS'),
            Promotion(title='Referral Bonus',     description='Invite friends and earn 10% bonus for every friend who makes their first deposit of $20+.', bonus_pct=10, bonus_label='PER REFERRAL'),
        ]
        db.session.add_all(promos)

    db.session.commit()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True, port=5000)
