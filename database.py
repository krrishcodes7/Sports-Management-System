"""SQLite persistence layer for the Sports Tournament Management System."""

import os
import sqlite3
from werkzeug.security import generate_password_hash
from data_store import (
    SPORTS,
    build_brackets,
    build_live_results,
    build_teams_and_players,
)

DB_PATH = os.environ.get('DATABASE_PATH', os.path.join(os.path.dirname(__file__), 'sports.db'))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            access_level TEXT NOT NULL DEFAULT 'user'
        );

        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            sport TEXT NOT NULL,
            coach TEXT NOT NULL,
            wins INTEGER NOT NULL DEFAULT 0,
            losses INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            jersey INTEGER NOT NULL,
            team_name TEXT NOT NULL,
            sport TEXT NOT NULL,
            role TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sport TEXT NOT NULL,
            match_name TEXT NOT NULL,
            match_date TEXT NOT NULL,
            match_time TEXT NOT NULL,
            venue TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS live_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sport TEXT NOT NULL,
            match_name TEXT NOT NULL,
            team1 TEXT NOT NULL,
            score1 TEXT NOT NULL,
            team2 TEXT NOT NULL,
            score2 TEXT NOT NULL,
            status TEXT NOT NULL,
            venue TEXT NOT NULL,
            round_name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS bracket_matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sport TEXT NOT NULL,
            round_name TEXT NOT NULL,
            team1 TEXT NOT NULL,
            score1 TEXT NOT NULL,
            team2 TEXT NOT NULL,
            score2 TEXT NOT NULL,
            winner TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            player_name TEXT NOT NULL,
            team_name TEXT NOT NULL,
            sport TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    # Seed users if empty
    if cur.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0:
        cur.executemany(
            'INSERT INTO users (username, password_hash, access_level) VALUES (?, ?, ?)',
            [
                ('admin', generate_password_hash('admin123'), 'admin'),
                ('user', generate_password_hash('user123'), 'user'),
            ],
        )

    # Seed 20 teams and 420 players if empty
    if cur.execute('SELECT COUNT(*) FROM teams').fetchone()[0] == 0:
        teams_seed, players_seed = build_teams_and_players()
        cur.executemany(
            'INSERT INTO teams (name, sport, coach, wins, losses) VALUES (?, ?, ?, ?, ?)',
            [(t['name'], t['sport'], t['coach'], t['wins'], t['losses']) for t in teams_seed],
        )
        cur.executemany(
            'INSERT INTO players (name, jersey, team_name, sport, role) VALUES (?, ?, ?, ?, ?)',
            [(p['name'], p['jersey'], p['team'], p['sport'], p['role']) for p in players_seed],
        )

    # Seed schedules if empty
    if cur.execute('SELECT COUNT(*) FROM schedules').fetchone()[0] == 0:
        initial_schedules = [
            ('Football', 'Falcons vs Titans', '2024-09-11', '10:00 AM', 'Stadium A'),
            ('Football', 'Warriors vs Phoenix', '2024-09-12', '02:00 PM', 'Stadium B'),
            ('Basketball', 'Vipers vs Spartans', '2024-09-11', '12:00 PM', 'Arena 1'),
            ('Basketball', 'Blaze vs Thunder', '2024-09-12', '04:00 PM', 'Arena 2'),
            ('Tennis', 'Hawks vs Lions', '2024-09-11', '09:00 AM', 'Court 1'),
            ('Tennis', 'Tigers vs Raptors', '2024-09-12', '03:00 PM', 'Court 2'),
            ('Cricket', 'Eagles vs Wolves', '2024-12-06', '11:00 AM', 'Cricket Ground A'),
            ('Cricket', 'Sharks vs Knights', '2024-12-07', '01:00 PM', 'Cricket Ground B'),
            ('Volleyball', 'Panthers vs Dragons', '2024-12-06', '02:00 PM', 'Volleyball Court 1'),
            ('Volleyball', 'Cobras vs Titans', '2024-12-07', '04:00 PM', 'Volleyball Court 2'),
            ('Badminton', 'Tigers vs Raptors', '2024-12-06', '10:00 AM', 'Badminton Hall 1'),
            ('Badminton', 'Strikers vs Hawks', '2024-12-07', '12:00 PM', 'Badminton Hall 2'),
        ]
        cur.executemany(
            'INSERT INTO schedules (sport, match_name, match_date, match_time, venue) VALUES (?, ?, ?, ?, ?)',
            initial_schedules,
        )

    # Seed live results if empty
    if cur.execute('SELECT COUNT(*) FROM live_results').fetchone()[0] == 0:
        for r in build_live_results():
            cur.execute(
                '''INSERT INTO live_results
                   (sport, match_name, team1, score1, team2, score2, status, venue, round_name)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (r['sport'], r['match'], r['team1'], r['score1'], r['team2'], r['score2'], r['status'], r['venue'], r['round']),
            )

    # Seed brackets if empty
    if cur.execute('SELECT COUNT(*) FROM bracket_matches').fetchone()[0] == 0:
        brackets_seed = build_brackets()
        for sport, data in brackets_seed.items():
            for rnd in data['rounds']:
                for m in rnd['matches']:
                    cur.execute(
                        '''INSERT INTO bracket_matches
                           (sport, round_name, team1, score1, team2, score2, winner)
                           VALUES (?, ?, ?, ?, ?, ?, ?)''',
                        (sport, rnd['name'], m['team1'], str(m['score1']), m['team2'], str(m['score2']), m['winner']),
                    )

    conn.commit()
    conn.close()
