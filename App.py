import os
from flask import Flask, jsonify, render_template, request, redirect, url_for, session, send_file
from werkzeug.security import check_password_hash, generate_password_hash
from certificate_generator import generate_certificate
from data_store import SPORTS
from database import get_db, init_db

app = Flask(__name__, template_folder='.', static_folder='static')
app.secret_key = os.environ.get('SECRET_KEY', 'sports-management-secret-key')

init_db()

tournaments = [
    {
        'name': 'Spring Sports Fest',
        'date': '2024-09-10',
        'sports': [
            {'name': 'Football', 'status': 'completed'},
            {'name': 'Basketball', 'status': 'completed'},
            {'name': 'Tennis', 'status': 'completed'},
        ],
        'winners': {'Football': 'Falcons', 'Basketball': 'Vipers', 'Tennis': 'Hawks'},
    },
    {
        'name': 'Winter Games',
        'date': '2024-12-05',
        'sports': [
            {'name': 'Cricket', 'status': 'ongoing'},
            {'name': 'Volleyball', 'status': 'ongoing'},
            {'name': 'Badminton', 'status': 'ongoing'},
        ],
        'winners': {},
    },
]

rules_and_regulations = {
    'Football': '1. Two halves of 45 minutes each. 2. Each team consists of 11 players including the goalkeeper. 3. Offside rule applies.',
    'Basketball': '1. Four quarters of 12 minutes each. 2. Each team fields 5 players. 3. Three-point line is 23.75 feet from the basket.',
    'Tennis': '1. Matches are played in best of 3 sets. 2. Players serve from behind the baseline. 3. Ball must land within opponent service box.',
    'Cricket': '1. Each team consists of 11 players. 2. 20-over innings format. 3. Standard ICC fielding restrictions apply.',
    'Volleyball': '1. Each team has 6 players on the court. 2. Matches are best of 5 sets. 3. Rally scoring to 25 points.',
    'Badminton': '1. Best of 3 games to 21 points. 2. Players use shuttlecock and rackets. 3. 2-point lead required from 20-all.',
}

winners = {
    'Football': {'name': 'Falcons', 'certificate_details': {'team_name': 'Falcons', 'event': 'Football Championship'}},
    'Basketball': {'name': 'Vipers', 'certificate_details': {'team_name': 'Vipers', 'event': 'Basketball Tournament'}},
    'Tennis': {'name': 'Hawks', 'certificate_details': {'team_name': 'Hawks', 'event': 'Tennis Open'}},
}


def fetch_teams_with_counts(conn, sport=''):
    query = '''
        SELECT t.id, t.name, t.sport, t.coach, t.wins, t.losses, COUNT(p.id) AS player_count
        FROM teams t
        LEFT JOIN players p ON p.team_name = t.name
    '''
    params = []
    if sport:
        query += ' WHERE t.sport = ?'
        params.append(sport)
    query += ' GROUP BY t.id ORDER BY t.id'
    return [dict(row) for row in conn.execute(query, params).fetchall()]


def fetch_bracket_for_sport(conn, sport):
    rows = conn.execute(
        'SELECT round_name, team1, score1, team2, score2, winner FROM bracket_matches WHERE sport = ? ORDER BY id',
        (sport,),
    ).fetchall()
    rounds_map = {}
    for row in rows:
        rounds_map.setdefault(row['round_name'], []).append(dict(row))
    rounds = [{'name': rname, 'matches': matches} for rname, matches in rounds_map.items()]
    champion = 'TBD (Live)'
    if rounds and rounds[-1]['name'] == 'Final' and rounds[-1]['matches']:
        final_winner = rounds[-1]['matches'][0]['winner']
        if final_winner not in ('Upcoming', 'In Progress', ''):
            champion = final_winner
    return {'champion': champion, 'rounds': rounds}


@app.context_processor
def inject_globals():
    conn = get_db()
    try:
        total_teams = conn.execute('SELECT COUNT(*) FROM teams').fetchone()[0]
        total_players = conn.execute('SELECT COUNT(*) FROM players').fetchone()[0]
    finally:
        conn.close()
    return {
        'user': session.get('user'),
        'all_sports': SPORTS,
        'total_teams': total_teams,
        'total_players': total_players,
    }


@app.route('/')
def home():
    conn = get_db()
    try:
        live_rows = [
            dict(r) for r in conn.execute(
                'SELECT id, sport, match_name AS match, team1, score1, team2, score2, status, venue, round_name AS round FROM live_results ORDER BY id LIMIT 4'
            ).fetchall()
        ]
        live_count = conn.execute("SELECT COUNT(*) FROM live_results WHERE status = 'LIVE'").fetchone()[0]
        featured_teams = fetch_teams_with_counts(conn)[:6]
    finally:
        conn.close()

    return render_template(
        'home.html',
        tournaments=tournaments,
        live_results=live_rows,
        live_count=live_count,
        teams=featured_teams,
    )


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        conn = get_db()
        try:
            user = conn.execute('SELECT username, password_hash, access_level FROM users WHERE username = ?', (username,)).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user'] = {'username': user['username'], 'access_level': user['access_level']}
            return redirect(url_for('home'))
        error = 'Invalid credentials. Try admin/admin123, user/user123, or sign up below.'
    return render_template('Login.html', error=error)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if len(username) < 3 or len(password) < 4:
            error = 'Username must be at least 3 chars and password at least 4 chars.'
        else:
            conn = get_db()
            try:
                existing = conn.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
                if existing:
                    error = 'Username already exists.'
                else:
                    conn.execute(
                        'INSERT INTO users (username, password_hash, access_level) VALUES (?, ?, ?)',
                        (username, generate_password_hash(password), 'user'),
                    )
                    conn.commit()
                    session['user'] = {'username': username, 'access_level': 'user'}
                    return redirect(url_for('home'))
            finally:
                conn.close()
    return render_template('signup.html', error=error)


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))


@app.route('/teams')
def view_teams():
    selected_sport = request.args.get('sport', '').strip()
    selected_team = request.args.get('team', '').strip()
    query = request.args.get('q', '').strip()
    show_all = request.args.get('show', '') == 'all'
    page = max(1, request.args.get('page', 1, type=int))
    per_page = 50

    conn = get_db()
    try:
        all_teams = fetch_teams_with_counts(conn)
        filtered_teams = [t for t in all_teams if not selected_sport or t['sport'] == selected_sport]

        sql = 'SELECT id, name, jersey, team_name AS team, sport, role FROM players WHERE 1=1'
        params = []
        if selected_sport:
            sql += ' AND sport = ?'
            params.append(selected_sport)
        if selected_team:
            sql += ' AND team_name = ?'
            params.append(selected_team)
        if query:
            sql += ' AND (LOWER(name) LIKE ? OR LOWER(team_name) LIKE ? OR LOWER(role) LIKE ?)'
            like_q = f'%{query.lower()}%'
            params.extend([like_q, like_q, like_q])
        sql += ' ORDER BY id ASC'

        all_matching = [dict(r) for r in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()

    total_matching = len(all_matching)
    if show_all:
        paged_players = all_matching
        total_pages = 1
        page = 1
    else:
        total_pages = max(1, (total_matching + per_page - 1) // per_page)
        page = min(page, total_pages)
        start = (page - 1) * per_page
        paged_players = all_matching[start:start + per_page]

    return render_template(
        'teams.html',
        teams=filtered_teams,
        all_teams=all_teams,
        players=paged_players,
        filtered_player_count=total_matching,
        selected_sport=selected_sport,
        selected_team=selected_team,
        query=query,
        page=page,
        total_pages=total_pages,
        show_all=show_all,
    )


@app.route('/brackets')
@app.route('/brackets/<sport>')
def view_brackets(sport='Football'):
    if sport not in SPORTS:
        sport = 'Football'
    conn = get_db()
    try:
        bracket = fetch_bracket_for_sport(conn, sport)
    finally:
        conn.close()
    return render_template('brackets.html', sport=sport, bracket=bracket)


@app.route('/results')
def view_results():
    status_filter = request.args.get('status', '').upper()
    conn = get_db()
    try:
        sql = 'SELECT id, sport, match_name AS match, team1, score1, team2, score2, status, venue, round_name AS round FROM live_results'
        params = []
        if status_filter in ('LIVE', 'COMPLETED', 'UPCOMING'):
            sql += ' WHERE status = ?'
            params.append(status_filter)
        sql += ' ORDER BY id'
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()
    return render_template('results.html', results=rows, status_filter=status_filter)


@app.route('/admin/results/<int:match_id>', methods=['POST'])
def update_result(match_id):
    user = session.get('user', {})
    if user.get('access_level') != 'admin':
        return 'Access denied. Only admins can update live results.', 403

    score1 = request.form.get('score1', '').strip()
    score2 = request.form.get('score2', '').strip()
    status = request.form.get('status', 'LIVE').upper()

    conn = get_db()
    try:
        match = conn.execute('SELECT * FROM live_results WHERE id = ?', (match_id,)).fetchone()
        if match:
            conn.execute(
                'UPDATE live_results SET score1 = ?, score2 = ?, status = ? WHERE id = ?',
                (score1, score2, status, match_id),
            )
            # Sync bracket match if team1/team2 match in bracket_matches
            winner_val = 'In Progress'
            if status == 'COMPLETED':
                winner_val = match['team1'] if score1 >= score2 else match['team2']
            elif status == 'UPCOMING':
                winner_val = 'Upcoming'
            conn.execute(
                '''UPDATE bracket_matches
                   SET score1 = ?, score2 = ?, winner = ?
                   WHERE sport = ? AND team1 = ? AND team2 = ?''',
                (score1, score2, winner_val, match['sport'], match['team1'], match['team2']),
            )
            conn.commit()
    finally:
        conn.close()
    return redirect(url_for('view_results'))


@app.route('/tournaments')
def view_tournaments():
    return render_template('Tournaments.html', tournaments=tournaments)


@app.route('/tournament/<tournament_name>')
def tournament_details(tournament_name):
    tournament = next((t for t in tournaments if t['name'] == tournament_name), None)
    if tournament:
        return render_template("Tournament's Details.html", tournament=tournament)
    return 'Tournament not found.', 404


@app.route('/sport/<sport>')
def sport_details(sport):
    sport_info = next((s for t in tournaments for s in t['sports'] if s['name'] == sport), None)
    if not sport_info:
        return 'Sport not found.', 404

    conn = get_db()
    try:
        schedule = [
            dict(r) for r in conn.execute(
                'SELECT match_name AS match, match_date AS date, match_time AS time, venue FROM schedules WHERE sport = ? ORDER BY id',
                (sport,),
            ).fetchall()
        ]
        sport_teams = fetch_teams_with_counts(conn, sport=sport)
    finally:
        conn.close()

    rules = rules_and_regulations.get(sport, 'No rules available.')
    return render_template(
        "sport's detail.html",
        sport=sport,
        schedule=schedule,
        rules=rules,
        sport_status=sport_info['status'],
        sport_teams=sport_teams,
    )


@app.route('/register', methods=['GET', 'POST'])
@app.route('/register/<sport>', methods=['GET', 'POST'])
def register(sport='Football'):
    if sport not in SPORTS:
        sport = 'Football'
    message = None

    conn = get_db()
    try:
        if request.method == 'POST':
            chosen_sport = request.form.get('sport', sport)
            if chosen_sport not in SPORTS:
                chosen_sport = sport
            player_name = request.form.get('player_name', '').strip()
            team_name = request.form.get('team_name', '').strip() or 'Falcons'
            role = request.form.get('role', 'Player').strip() or 'Player'
            username = session.get('user', {}).get('username', 'guest')

            if player_name:
                next_jersey = conn.execute('SELECT COUNT(*) FROM players').fetchone()[0] % 99 + 1
                conn.execute(
                    'INSERT INTO players (name, jersey, team_name, sport, role) VALUES (?, ?, ?, ?, ?)',
                    (player_name, next_jersey, team_name, chosen_sport, role),
                )
                conn.execute(
                    'INSERT INTO registrations (username, player_name, team_name, sport, role) VALUES (?, ?, ?, ?, ?)',
                    (username, player_name, team_name, chosen_sport, role),
                )
                conn.commit()
                message = f'{player_name} registered for {chosen_sport} ({team_name}) and saved to database!'
                sport = chosen_sport

        all_teams = fetch_teams_with_counts(conn)
        recent_regs = [
            dict(r) for r in conn.execute(
                'SELECT player_name, team_name, role FROM registrations WHERE sport = ? ORDER BY id DESC LIMIT 20',
                (sport,),
            ).fetchall()
        ]
    finally:
        conn.close()

    return render_template(
        'registration.html',
        sport=sport,
        teams=all_teams,
        registrations=recent_regs,
        message=message,
    )


@app.route('/schedules')
def all_schedules():
    conn = get_db()
    try:
        rows = conn.execute(
            'SELECT sport, match_name AS match, match_date AS date, match_time AS time, venue FROM schedules ORDER BY id'
        ).fetchall()
    finally:
        conn.close()

    schedules_map = {s: [] for s in SPORTS}
    for r in rows:
        schedules_map.setdefault(r['sport'], []).append(dict(r))
    return render_template('schedule.html', sport='All Sports', schedules_map=schedules_map, schedule=None)


@app.route('/schedule/<sport>')
def view_schedule(sport):
    conn = get_db()
    try:
        schedule = [
            dict(r) for r in conn.execute(
                'SELECT match_name AS match, match_date AS date, match_time AS time, venue FROM schedules WHERE sport = ? ORDER BY id',
                (sport,),
            ).fetchall()
        ]
    finally:
        conn.close()
    return render_template('schedule.html', sport=sport, schedule=schedule, schedules_map=None)


@app.route('/admin/schedule/<sport>', methods=['GET', 'POST'])
def manage_schedule(sport):
    user = session.get('user', {})
    if user.get('access_level') != 'admin':
        return 'Access denied. Only admins can manage schedules.', 403

    if request.method == 'POST':
        match = request.form.get('match', '').strip()
        date = request.form.get('date', '').strip()
        time = request.form.get('time', '').strip()
        venue = request.form.get('venue', 'Main Ground').strip() or 'Main Ground'
        if match and date and time:
            conn = get_db()
            try:
                conn.execute(
                    'INSERT INTO schedules (sport, match_name, match_date, match_time, venue) VALUES (?, ?, ?, ?, ?)',
                    (sport, match, date, time, venue),
                )
                conn.commit()
            finally:
                conn.close()
        return redirect(url_for('view_schedule', sport=sport))

    return render_template('management_schedule.html', sport=sport)


@app.route('/generate_certificate/<sport>')
def generate_certificate_route(sport):
    winner = winners.get(sport)
    if not winner:
        return 'Winner not found.', 404

    file_name = generate_certificate(winner)
    return send_file(file_name, as_attachment=True)


# REST JSON API endpoints
@app.route('/api/teams')
def api_teams():
    sport = request.args.get('sport', '').strip()
    conn = get_db()
    try:
        data = fetch_teams_with_counts(conn, sport=sport)
    finally:
        conn.close()
    return jsonify({'count': len(data), 'teams': data})


@app.route('/api/players')
def api_players():
    sport = request.args.get('sport', '').strip()
    team = request.args.get('team', '').strip()
    conn = get_db()
    try:
        sql = 'SELECT id, name, jersey, team_name AS team, sport, role FROM players WHERE 1=1'
        params = []
        if sport:
            sql += ' AND sport = ?'
            params.append(sport)
        if team:
            sql += ' AND team_name = ?'
            params.append(team)
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()
    return jsonify({'count': len(rows), 'players': rows})


@app.route('/api/results')
def api_results():
    conn = get_db()
    try:
        rows = [
            dict(r) for r in conn.execute(
                'SELECT id, sport, match_name AS match, team1, score1, team2, score2, status, venue, round_name AS round FROM live_results ORDER BY id'
            ).fetchall()
        ]
    finally:
        conn.close()
    return jsonify({'count': len(rows), 'results': rows})


@app.route('/api/brackets/<sport>')
def api_brackets(sport):
    if sport not in SPORTS:
        return jsonify({'error': 'Sport not found'}), 404
    conn = get_db()
    try:
        data = fetch_bracket_for_sport(conn, sport)
    finally:
        conn.close()
    return jsonify({'sport': sport, **data})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
