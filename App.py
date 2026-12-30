import os
from flask import Flask, render_template, request, redirect, url_for, session, send_file
from certificate_generator import generate_certificate
from data_store import (
    SPORTS,
    build_brackets,
    build_live_results,
    build_teams_and_players,
)

app = Flask(__name__, template_folder='.', static_folder='static')
app.secret_key = os.environ.get('SECRET_KEY', 'sports-management-secret-key')

users = {
    'admin': {'password': 'admin123', 'access_level': 'admin'},
    'user': {'password': 'user123', 'access_level': 'user'},
}

teams, players = build_teams_and_players()
brackets = build_brackets()
live_results = build_live_results()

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

registrations = {sport: [] for sport in SPORTS}

schedules = {
    'Football': [
        {'match': 'Falcons vs Titans', 'date': '2024-09-11', 'time': '10:00 AM', 'venue': 'Stadium A'},
        {'match': 'Warriors vs Phoenix', 'date': '2024-09-12', 'time': '02:00 PM', 'venue': 'Stadium B'},
    ],
    'Basketball': [
        {'match': 'Vipers vs Spartans', 'date': '2024-09-11', 'time': '12:00 PM', 'venue': 'Arena 1'},
        {'match': 'Blaze vs Thunder', 'date': '2024-09-12', 'time': '04:00 PM', 'venue': 'Arena 2'},
    ],
    'Tennis': [
        {'match': 'Hawks vs Lions', 'date': '2024-09-11', 'time': '09:00 AM', 'venue': 'Court 1'},
        {'match': 'Tigers vs Raptors', 'date': '2024-09-12', 'time': '03:00 PM', 'venue': 'Court 2'},
    ],
    'Cricket': [
        {'match': 'Eagles vs Wolves', 'date': '2024-12-06', 'time': '11:00 AM', 'venue': 'Cricket Ground A'},
        {'match': 'Sharks vs Knights', 'date': '2024-12-07', 'time': '01:00 PM', 'venue': 'Cricket Ground B'},
    ],
    'Volleyball': [
        {'match': 'Panthers vs Dragons', 'date': '2024-12-06', 'time': '02:00 PM', 'venue': 'Volleyball Court 1'},
        {'match': 'Cobras vs Titans', 'date': '2024-12-07', 'time': '04:00 PM', 'venue': 'Volleyball Court 2'},
    ],
    'Badminton': [
        {'match': 'Tigers vs Raptors', 'date': '2024-12-06', 'time': '10:00 AM', 'venue': 'Badminton Hall 1'},
        {'match': 'Strikers vs Hawks', 'date': '2024-12-07', 'time': '12:00 PM', 'venue': 'Badminton Hall 2'},
    ],
}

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


@app.context_processor
def inject_globals():
    return {
        'user': session.get('user'),
        'all_sports': SPORTS,
        'total_teams': len(teams),
        'total_players': len(players),
    }


@app.route('/')
def home():
    live_count = sum(1 for r in live_results if r['status'] == 'LIVE')
    return render_template(
        'home.html',
        tournaments=tournaments,
        live_results=live_results[:4],
        live_count=live_count,
        teams=teams[:6],
    )


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = users.get(username)
        if user and user['password'] == password:
            session['user'] = {'username': username, 'access_level': user['access_level']}
            return redirect(url_for('home'))
        error = 'Invalid credentials. Try admin/admin123 or user/user123.'
    return render_template('Login.html', error=error)


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))


@app.route('/teams')
def view_teams():
    selected_sport = request.args.get('sport', '').strip()
    selected_team = request.args.get('team', '').strip()
    query = request.args.get('q', '').strip().lower()

    filtered_teams = [t for t in teams if not selected_sport or t['sport'] == selected_sport]
    filtered_players = players
    if selected_sport:
        filtered_players = [p for p in filtered_players if p['sport'] == selected_sport]
    if selected_team:
        filtered_players = [p for p in filtered_players if p['team'] == selected_team]
    if query:
        filtered_players = [
            p for p in filtered_players
            if query in p['name'].lower() or query in p['team'].lower() or query in p['role'].lower()
        ]

    return render_template(
        'teams.html',
        teams=filtered_teams,
        all_teams=teams,
        players=filtered_players[:100],
        filtered_player_count=len(filtered_players),
        selected_sport=selected_sport,
        selected_team=selected_team,
        query=request.args.get('q', ''),
    )


@app.route('/brackets')
@app.route('/brackets/<sport>')
def view_brackets(sport='Football'):
    if sport not in brackets:
        sport = 'Football'
    return render_template(
        'brackets.html',
        sport=sport,
        bracket=brackets[sport],
    )


@app.route('/results')
def view_results():
    status_filter = request.args.get('status', '').upper()
    filtered = [r for r in live_results if not status_filter or r['status'] == status_filter]
    return render_template('results.html', results=filtered, status_filter=status_filter)


@app.route('/admin/results/<int:match_id>', methods=['POST'])
def update_result(match_id):
    user = session.get('user', {})
    if user.get('access_level') != 'admin':
        return 'Access denied. Only admins can update live results.', 403

    for match in live_results:
        if match['id'] == match_id:
            match['score1'] = request.form.get('score1', match['score1']).strip()
            match['score2'] = request.form.get('score2', match['score2']).strip()
            match['status'] = request.form.get('status', match['status']).upper()
            break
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

    schedule = schedules.get(sport, [])
    rules = rules_and_regulations.get(sport, 'No rules available.')
    sport_teams = [t for t in teams if t['sport'] == sport]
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

    if request.method == 'POST':
        chosen_sport = request.form.get('sport', sport)
        if chosen_sport not in SPORTS:
            chosen_sport = sport
        player_name = request.form.get('player_name', '').strip()
        team_name = request.form.get('team_name', '').strip() or 'Free Agent'
        role = request.form.get('role', 'Player').strip()
        username = session.get('user', {}).get('username', 'guest')

        if player_name:
            registrations.setdefault(chosen_sport, []).append({
                'username': username,
                'player_name': player_name,
                'team_name': team_name,
                'role': role,
            })
            players.insert(0, {
                'id': len(players) + 1,
                'name': player_name,
                'jersey': len(players) % 99 + 1,
                'team': team_name,
                'sport': chosen_sport,
                'role': role,
            })
            for t in teams:
                if t['name'] == team_name:
                    t['player_count'] += 1
                    break
            message = f'{player_name} registered for {chosen_sport} ({team_name})!'
            sport = chosen_sport

    return render_template(
        'registration.html',
        sport=sport,
        teams=teams,
        registrations=registrations.get(sport, []),
        message=message,
    )


@app.route('/schedules')
def all_schedules():
    return render_template('schedule.html', sport='All Sports', schedules_map=schedules, schedule=None)


@app.route('/schedule/<sport>')
def view_schedule(sport):
    schedule = schedules.get(sport, [])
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
            schedules.setdefault(sport, []).append({
                'match': match,
                'date': date,
                'time': time,
                'venue': venue,
            })
        return redirect(url_for('view_schedule', sport=sport))

    return render_template('management_schedule.html', sport=sport)


@app.route('/generate_certificate/<sport>')
def generate_certificate_route(sport):
    winner = winners.get(sport)
    if not winner:
        return 'Winner not found.', 404

    file_name = generate_certificate(winner)
    return send_file(file_name, as_attachment=True)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
