"""Seed data and state helpers for the Sports Tournament Management System."""

SPORTS = ['Football', 'Basketball', 'Tennis', 'Cricket', 'Volleyball', 'Badminton']

TEAM_DEFINITIONS = [
    ('Falcons', 'Football', 'Coach R. Verma'),
    ('Titans', 'Football', 'Coach A. Deshmukh'),
    ('Warriors', 'Football', 'Coach S. Nair'),
    ('Phoenix', 'Football', 'Coach M. Kulkarni'),
    ('Vipers', 'Basketball', 'Coach K. Sharma'),
    ('Spartans', 'Basketball', 'Coach P. Joshi'),
    ('Blaze', 'Basketball', 'Coach D. Mehta'),
    ('Thunder', 'Basketball', 'Coach V. Rao'),
    ('Eagles', 'Cricket', 'Coach R. Patil'),
    ('Wolves', 'Cricket', 'Coach N. Gupta'),
    ('Sharks', 'Cricket', 'Coach T. Iyer'),
    ('Knights', 'Cricket', 'Coach H. Singh'),
    ('Panthers', 'Volleyball', 'Coach S. Pawar'),
    ('Dragons', 'Volleyball', 'Coach A. Kulkarni'),
    ('Cobras', 'Volleyball', 'Coach Y. Jadhav'),
    ('Hawks', 'Tennis', 'Coach M. Bhosale'),
    ('Lions', 'Tennis', 'Coach P. Sawant'),
    ('Tigers', 'Badminton', 'Coach R. Chavan'),
    ('Raptors', 'Badminton', 'Coach K. Gokhale'),
    ('Strikers', 'Badminton', 'Coach S. Kale'),
]

FIRST_NAMES = [
    'Aarav', 'Vivaan', 'Aditya', 'Vihaan', 'Arjun', 'Sai', 'Reyansh', 'Ayaan',
    'Krishna', 'Ishaan', 'Shaurya', 'Atharv', 'Advait', 'Pranav', 'Kabir',
    'Rohan', 'Karan', 'Siddharth', 'Nikhil', 'Varun', 'Tanvi', 'Ananya',
    'Diya', 'Isha', 'Kavya', 'Meera', 'Neha', 'Pooja', 'Riya', 'Sanya',
]

LAST_NAMES = [
    'Patil', 'Chavan', 'Sharma', 'Verma', 'Kulkarni', 'Deshmukh', 'Joshi',
    'Nair', 'Singh', 'Gupta', 'Iyer', 'Rao', 'Mehta', 'Pawar', 'Jadhav',
    'Bhosale', 'Sawant', 'Gokhale', 'Kale', 'More',
]

ROLES_BY_SPORT = {
    'Football': ['Forward', 'Midfielder', 'Defender', 'Goalkeeper'],
    'Basketball': ['Point Guard', 'Shooting Guard', 'Small Forward', 'Center'],
    'Cricket': ['Batsman', 'Bowler', 'All-Rounder', 'Wicketkeeper'],
    'Volleyball': ['Setter', 'Outside Hitter', 'Middle Blocker', 'Libero'],
    'Tennis': ['Singles', 'Doubles', 'All-Court', 'Baseline'],
    'Badminton': ['Singles', 'Doubles', 'Mixed Doubles', 'All-Rounder'],
}


def build_teams_and_players():
    """Create 20 teams with 21 players each (420 players total)."""
    teams = []
    players = []
    player_id = 1

    for idx, (team_name, sport, coach) in enumerate(TEAM_DEFINITIONS, start=1):
        roles = ROLES_BY_SPORT[sport]
        team_players = []
        for p_num in range(1, 22):  # 20 * 21 = 420 players
            first = FIRST_NAMES[(idx * 7 + p_num) % len(FIRST_NAMES)]
            last = LAST_NAMES[(idx * 3 + p_num * 2) % len(LAST_NAMES)]
            player = {
                'id': player_id,
                'name': f'{first} {last}',
                'jersey': p_num,
                'team': team_name,
                'sport': sport,
                'role': roles[(p_num - 1) % len(roles)],
            }
            players.append(player)
            team_players.append(player)
            player_id += 1

        teams.append({
            'id': idx,
            'name': team_name,
            'sport': sport,
            'coach': coach,
            'player_count': len(team_players),
            'wins': (idx * 2) % 6 + 1,
            'losses': idx % 3,
        })

    return teams, players


def build_brackets():
    """Return knockout bracket rounds (Quarterfinals, Semifinals, Final) per sport."""
    return {
        'Football': {
            'champion': 'Falcons',
            'rounds': [
                {
                    'name': 'Quarterfinals',
                    'matches': [
                        {'team1': 'Falcons', 'score1': 3, 'team2': 'Strikers', 'score2': 1, 'winner': 'Falcons'},
                        {'team1': 'Titans', 'score1': 2, 'team2': 'Hawks', 'score2': 0, 'winner': 'Titans'},
                        {'team1': 'Warriors', 'score1': 2, 'team2': 'Wolves', 'score2': 1, 'winner': 'Warriors'},
                        {'team1': 'Phoenix', 'score1': 4, 'team2': 'Vipers', 'score2': 2, 'winner': 'Phoenix'},
                    ],
                },
                {
                    'name': 'Semifinals',
                    'matches': [
                        {'team1': 'Falcons', 'score1': 2, 'team2': 'Titans', 'score2': 1, 'winner': 'Falcons'},
                        {'team1': 'Warriors', 'score1': 1, 'team2': 'Phoenix', 'score2': 3, 'winner': 'Phoenix'},
                    ],
                },
                {
                    'name': 'Final',
                    'matches': [
                        {'team1': 'Falcons', 'score1': 2, 'team2': 'Phoenix', 'score2': 1, 'winner': 'Falcons'},
                    ],
                },
            ],
        },
        'Basketball': {
            'champion': 'Vipers',
            'rounds': [
                {
                    'name': 'Quarterfinals',
                    'matches': [
                        {'team1': 'Vipers', 'score1': 78, 'team2': 'Lions', 'score2': 64, 'winner': 'Vipers'},
                        {'team1': 'Spartans', 'score1': 71, 'team2': 'Tigers', 'score2': 68, 'winner': 'Spartans'},
                        {'team1': 'Blaze', 'score1': 84, 'team2': 'Knights', 'score2': 75, 'winner': 'Blaze'},
                        {'team1': 'Thunder', 'score1': 69, 'team2': 'Sharks', 'score2': 60, 'winner': 'Thunder'},
                    ],
                },
                {
                    'name': 'Semifinals',
                    'matches': [
                        {'team1': 'Vipers', 'score1': 82, 'team2': 'Spartans', 'score2': 74, 'winner': 'Vipers'},
                        {'team1': 'Blaze', 'score1': 76, 'team2': 'Thunder', 'score2': 79, 'winner': 'Thunder'},
                    ],
                },
                {
                    'name': 'Final',
                    'matches': [
                        {'team1': 'Vipers', 'score1': 88, 'team2': 'Thunder', 'score2': 81, 'winner': 'Vipers'},
                    ],
                },
            ],
        },
        'Cricket': {
            'champion': 'TBD (Live)',
            'rounds': [
                {
                    'name': 'Quarterfinals',
                    'matches': [
                        {'team1': 'Eagles', 'score1': '168/4', 'team2': 'Raptors', 'score2': '152/8', 'winner': 'Eagles'},
                        {'team1': 'Wolves', 'score1': '145/7', 'team2': 'Cobras', 'score2': '141/9', 'winner': 'Wolves'},
                        {'team1': 'Sharks', 'score1': '174/5', 'team2': 'Dragons', 'score2': '160/6', 'winner': 'Sharks'},
                        {'team1': 'Knights', 'score1': '159/6', 'team2': 'Panthers', 'score2': '148/9', 'winner': 'Knights'},
                    ],
                },
                {
                    'name': 'Semifinals',
                    'matches': [
                        {'team1': 'Eagles', 'score1': '162/5', 'team2': 'Wolves', 'score2': '149/8', 'winner': 'Eagles'},
                        {'team1': 'Sharks', 'score1': '142/3*', 'team2': 'Knights', 'score2': '155/7', 'winner': 'In Progress'},
                    ],
                },
                {
                    'name': 'Final',
                    'matches': [
                        {'team1': 'Eagles', 'score1': '-', 'team2': 'SF2 Winner', 'score2': '-', 'winner': 'Upcoming'},
                    ],
                },
            ],
        },
        'Volleyball': {
            'champion': 'TBD (Live)',
            'rounds': [
                {
                    'name': 'Semifinals',
                    'matches': [
                        {'team1': 'Panthers', 'score1': '3', 'team2': 'Dragons', 'score2': '1', 'winner': 'Panthers'},
                        {'team1': 'Cobras', 'score1': '2', 'team2': 'Titans', 'score2': '2', 'winner': 'In Progress'},
                    ],
                },
                {
                    'name': 'Final',
                    'matches': [
                        {'team1': 'Panthers', 'score1': '-', 'team2': 'SF2 Winner', 'score2': '-', 'winner': 'Upcoming'},
                    ],
                },
            ],
        },
        'Tennis': {
            'champion': 'Hawks',
            'rounds': [
                {
                    'name': 'Semifinals',
                    'matches': [
                        {'team1': 'Hawks', 'score1': '6-4, 6-3', 'team2': 'Lions', 'score2': '4-6, 3-6', 'winner': 'Hawks'},
                        {'team1': 'Tigers', 'score1': '7-5, 6-4', 'team2': 'Raptors', 'score2': '5-7, 4-6', 'winner': 'Tigers'},
                    ],
                },
                {
                    'name': 'Final',
                    'matches': [
                        {'team1': 'Hawks', 'score1': '6-3, 7-6', 'team2': 'Tigers', 'score2': '3-6, 6-7', 'winner': 'Hawks'},
                    ],
                },
            ],
        },
        'Badminton': {
            'champion': 'TBD (Live)',
            'rounds': [
                {
                    'name': 'Semifinals',
                    'matches': [
                        {'team1': 'Tigers', 'score1': '21-15, 21-18', 'team2': 'Raptors', 'score2': '15-21, 18-21', 'winner': 'Tigers'},
                        {'team1': 'Strikers', 'score1': '21-19, 14-12*', 'team2': 'Hawks', 'score2': '19-21, 12-14', 'winner': 'In Progress'},
                    ],
                },
                {
                    'name': 'Final',
                    'matches': [
                        {'team1': 'Tigers', 'score1': '-', 'team2': 'SF2 Winner', 'score2': '-', 'winner': 'Upcoming'},
                    ],
                },
            ],
        },
    }


def build_live_results():
    """Initial live, completed, and upcoming match results."""
    return [
        {
            'id': 1,
            'sport': 'Cricket',
            'match': 'Sharks vs Knights',
            'team1': 'Sharks',
            'score1': '142/3 (16.4 ov)',
            'team2': 'Knights',
            'score2': '155/7 (20 ov)',
            'status': 'LIVE',
            'venue': 'Cricket Ground A',
            'round': 'Semifinal 2',
        },
        {
            'id': 2,
            'sport': 'Volleyball',
            'match': 'Cobras vs Titans',
            'team1': 'Cobras',
            'score1': '2 sets (18-16)',
            'team2': 'Titans',
            'score2': '2 sets',
            'status': 'LIVE',
            'venue': 'Volleyball Court 1',
            'round': 'Semifinal 2',
        },
        {
            'id': 3,
            'sport': 'Badminton',
            'match': 'Strikers vs Hawks',
            'team1': 'Strikers',
            'score1': '21-19, 14-12',
            'team2': 'Hawks',
            'score2': '19-21, 12-14',
            'status': 'LIVE',
            'venue': 'Badminton Hall 1',
            'round': 'Semifinal 2',
        },
        {
            'id': 4,
            'sport': 'Football',
            'match': 'Falcons vs Phoenix',
            'team1': 'Falcons',
            'score1': '2',
            'team2': 'Phoenix',
            'score2': '1',
            'status': 'COMPLETED',
            'venue': 'Stadium A',
            'round': 'Final',
        },
        {
            'id': 5,
            'sport': 'Basketball',
            'match': 'Vipers vs Thunder',
            'team1': 'Vipers',
            'score1': '88',
            'team2': 'Thunder',
            'score2': '81',
            'status': 'COMPLETED',
            'venue': 'Arena 1',
            'round': 'Final',
        },
        {
            'id': 6,
            'sport': 'Tennis',
            'match': 'Hawks vs Tigers',
            'team1': 'Hawks',
            'score1': '6-3, 7-6',
            'team2': 'Tigers',
            'score2': '3-6, 6-7',
            'status': 'COMPLETED',
            'venue': 'Court 1',
            'round': 'Final',
        },
        {
            'id': 7,
            'sport': 'Cricket',
            'match': 'Eagles vs SF2 Winner',
            'team1': 'Eagles',
            'score1': 'TBD',
            'team2': 'SF2 Winner',
            'score2': 'TBD',
            'status': 'UPCOMING',
            'venue': 'Cricket Ground A',
            'round': 'Final',
        },
    ]
