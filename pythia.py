"""
PYTHIA — free prop + game-pick analyzer for NBA, NFL, CFB, CBB and tennis (ATP + WTA)
=====================================================================================

WHAT IT DOES   (run it and use the app — cards and charts, works on a phone)
  ⭐ Best bets     today's recommended game picks + props, reasons for each,
                   best Underdog entries with a suggested stake
  Player prop      one prop as a card: verdict, last-10 chart vs the line,
                   how the number was built, reasons for/against, nearby lines
  Build an entry   rank your picks, best power/flex entry, save the entry
  🎟️ Slips         tick bets in Best bets → one 2-, 3-, 4-, 5- and 6-pick slip, games spread
                   out (one bad game can't sink the night), repeats avoided and flagged;
                   the pre-game check re-checks them and rebuilds if something changed
  Game picks       every game ranked, or one game in full detail
  🎾 Tennis        every ATP/WTA singles match of the day: win chance, fair odds, the best
                   price at ~10 books + Kalshi, total games / game spread / set scores, Underdog
                   games-won lines, and every factor (see WHAT GOES INTO A TENNIS PICK)
  My picks         record, hit rate, profit/ROI, bankroll chart, success by
                   sport/stat/side/confidence, WHICH FACTORS ACTUALLY WORK,
                   beat-the-closing-line rate, and a pre-game re-check button
  🧪 Backtest      replays the season and grades game picks against the REAL
                   closing lines (free from ESPN; NFL backup from nflverse);
                   props are graded against real Underdog lines as you use it
                   (every board load and every checked prop is saved)
  Settings         data check, theme color, bankroll + loss limit, payouts,
                   online backup (when hosted), storage

UPDATES: the newest version lives on GitHub (UPDATE_REPO below). The Colab cell and
the Hugging Face app download it every time they start, and Settings → Updates
installs one without restarting anything by hand. Your data is never touched.

HOSTED ON HUGGING FACE (no Colab needed): put app.py, requirements.txt and
README.md in a Gradio Space; add secrets HF_TOKEN + PYTHIA_DATASET (and
APP_PASSWORD if the Space is public). Your data saves to a private dataset.

STORAGE
  Everything lives in ONE folder: My Drive/Pythia (or My Drive/SportsEdge if
  you started on the older version): picks.csv, entries.csv, settings.json,
  payouts.json, venues.json, board/ and games_cache.tar.gz (every downloaded
  game packed into one file — Colab works from a fast local copy).

WHAT GOES INTO A PLAYER PROJECTION   (re-tested on real games Dec 2026 — see ACCURACY PATCH)
  * Main estimate (75%): his expected minutes (football: touches) × his production per
    minute, both recency-weighted (QBs/receivers: a recent-games average). The older
    blend (machine learning + recent-form averages + per-minute × minutes) keeps 25%.
    The line itself gets a 20% vote.
  * Swing: his own out-of-sample misses, mixed with the league-wide swing for his level;
    rushing/receiving yards use a skewed curve (they're lopsided).
  * Teammates in/out: regulars ruled out tonight vs his recent games (+), regulars back after
    missing his recent games (−) — basketball by minutes, NFL by targets and carries.
  * Matchup: what the opponent allows in that stat as a whole team (tested better than by position).
  * Slips: same-game legs linked by how players' surprises really move together (measured).
  * NFL: Vegas team total per stat (measured 2012-25); wind per mph for game totals (measured 2010-25).
  * Basketball matchup = what the opponent allows in THAT stat (from box
    scores) and the game's expected pace.
  * His injury is scored for severity: the report's wording (soreness vs
    sprain vs tear), how long ago, games missed, and how he's actually played
    since. Not capped — a hurt player can drop a lot.
  * Odds use whole-number outcomes (pushes handled like Underdog: leg removed).
  * A machine-learning model trained on HIS games: last 5 / last 10 / season
    form, minutes or touches trend, rest days (back-to-backs), home/away and
    how much the opponent gives up in that exact stat
      - NFL: what the defense allows to HIS POSITION, week by week (nflverse)
      - NBA / college: opponent's points allowed per game (ESPN)
  * Then transparent adjustments, each printed with its multiplier:
      - Vegas implied team total vs his team's normal scoring (ESPN odds)
      - Teammates out: his real numbers with vs without them this season (football)
      - Blowout risk for starters (big spreads, basketball)
      - Game script (football): big favorites run more, big underdogs pass more
      - Weather (outdoor football): wind, rain/snow, cold at kickoff (Open-Meteo)
      - His own injury status is flagged (ESPN injury report)
  * 10,000 simulated games -> chance of OVER / UNDER
  * Shrunk toward 50% (CALIBRATION) because models are overconfident
  * Checked against Underdog's break-even, then backtested on his last 25 games

WHAT GOES INTO A TENNIS PICK   (ATP + WTA singles; weights re-learned on every build)
  * Rating per player, overall and per surface (hard / clay / grass), from every tour-level
    match of the last 9 seasons; bigger wins move it more; a new player starts from his
    ranking points. Indoor record beyond the rating counts separately.
  * Ranking points, best of 5 vs 3 (the better player's edge grows), small 250-level events
    (more upsets), the week before a Slam (favorites coast / pull out)
  * Fatigue: games played the last 3 days and 4–14 days ago (qualifying included, from ESPN)
  * Rust: weeks since his last match; injury: retired or withdrew recently and hasn't finished
    a match since; jet lag: changed continents in the last 10 days; recent form vs expectation;
    head-to-head beyond what ratings expect; home crowd (small fixed estimate)
  * Altitude, indoor/outdoor, surface and each player's tiebreak habit (big servers) drive
    total games; 20,000 simulated matches give sets, set scores, games won and game spreads
  * Market: the books' (incl. Pinnacle) no-vig price and Kalshi. The final chance blends
    model and market by weights learned against real closing odds; a bet needs a 3%+ average
    return at the best price on offer.

WHAT GOES INTO A TEAM PICK
  * Offense + defense rating for every team, fit on all results this season and
    last (recent games count more), with home court and rest (back-to-backs,
    short weeks, byes) learned from the data
  * Each team's own home / road tendency (shrunk, capped)
  * Injury impact (basketball, rough): regulars listed out cost points
  * Reasons shown: records, home/road records, streaks, last 10, rest, games in
    the last week, head-to-head, scoring, injuries, weather, field surface and
    each team's record on it, altitude
  * Weather adjustment to the total for outdoor football
  * NFL: who starts at QB tonight vs who's in the team's rating (EPA per play; sized from
    closing spreads 2013-26), and cover chances that know 3 and 7 are key numbers
  * Compared to the market spread, total and moneyline -> cover %, over %, edge
  * Walk-forward backtest: how it would have done on recent game days, including
    against the spread when ESPN still has those lines

FREE DATA SOURCES
  NBA  ESPN box scores                      no key   (NBA.com blocks Google Colab)
  NFL  nflreadpy (nflverse)                 no key
  CFB  CollegeFootballData.com              FREE key: collegefootballdata.com/key
  CBB  ESPN box scores                      no key
  ALL  ESPN scoreboard / odds / injuries / schedules, Open-Meteo weather — no key
  ODDS The Odds API — ~10 US sportsbooks   FREE key (500 credits/month): the-odds-api.com
       PrizePicks public board             no key (best effort — it often blocks servers)

MARKET CHECK (how outside odds change a pick)
  * Prop: sportsbook over/under odds have the vig removed and are averaged; they
    get 50% of the vote on the final chance (30% with just one book). If only
    PrizePicks has it, its line gets 20%. The "Market check" card shows all three.
  * Game: the consensus spread / total / win chance of ~10 books replaces ESPN's
    single book, and the best available line is shown.
  * Free-plan limits: game lines 3 credits per sport (kept 6 hours); props 1 credit
    per stat per game, bought only for the strongest Best bets candidates, up to
    your per-run limit (default 10). Props below that cut are model-only.

RUN IT IN GOOGLE COLAB (free) — one cell, saved once, always the newest version:
  !pip -q install gradio nflreadpy pyarrow
  !wget -q -O pythia.new "https://raw.githubusercontent.com/AromaAtlas/pythia/main/pythia.py?$(date +%s)" && [ -s pythia.new ] && mv pythia.new pythia.py
  %run pythia.py
  -> the app opens right there, plus a public link you can use on your phone.
  College football: paste your free key in the app's Settings tab.

HONEST LIMITS
  Nothing here sees late scratches announced after you run it, coaching
  decisions or motivation. Underdog payouts change, so check PAYOUTS below.
  Picks from the same game are linked with a rough correlation estimate, not
  a measured one. College hoops players with 6+ games this season are judged
  on this season only (rosters turn over). A good model finds soft lines more often than a guess
  does. It will still lose plenty of nights. Bet only what you're fine losing.
"""

import hashlib
import itertools
import threading
import json
import math
import os
import time

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import norm
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge

# =========================================================== SETTINGS =====

VERSION = "2026.12.13.6"     # bumped with every update
# Where updates come from (a public GitHub repo). The Colab cell and the Hugging Face
# app download the newest pythia.py from here every time they start.
UPDATE_REPO = os.environ.get("PYTHIA_REPO", "AromaAtlas/pythia")
UPDATE_BRANCH = os.environ.get("PYTHIA_BRANCH", "main")

SIMULATIONS = 10_000
CALIBRATION = 0.90          # props: 1.0 = trust the model fully; lower = more cautious
CALIBRATION_TEAM = 0.90     # game picks (learned separately from your results)
PROP_MARKET_WEIGHT = 0.20   # pull a prop projection 20% toward the line — the line is informed too
TEAM_MARKET_WEIGHT = 0.50   # blend game-pick numbers half with the betting market (it's sharp)
TEAM_MIN_PROB = 0.54        # game pick must be at least this likely (break-even at -110 is 52.4%)
RECENCY_HALF_LIFE = 40      # games: a game this many games ago counts half as much
CBB_MIN_GAMES_FOR_SKIP = 6  # college hoops: skip last season once a player has this many games this year
CACHE_DIR = os.environ.get("PROP_CACHE")   # None = automatic (see cache_dir)

# Underdog standard payouts (edit if the app shows different numbers)
POWER_PAYOUTS = {2: 3.0, 3: 6.0, 4: 10.0, 5: 20.0, 6: 37.5}
FLEX_PAYOUTS = {3: {3: 3.0, 2: 1.0},
                4: {4: 6.0, 3: 1.5},
                5: {5: 10.0, 4: 2.0, 3: 0.4},
                6: {6: 25.0, 5: 2.0, 4: 0.4}}
# Biggest entry the tool will build. Payouts change — edit them in the app's
# Settings tab to match what Underdog shows (saved for next time).
MAX_LEGS = 6
BREAK_EVEN = {f"{n}-pick power": (1 / p) ** (1 / n) for n, p in POWER_PAYOUTS.items() if n <= 4}
JUICE_BREAK_EVEN = 110 / 210  # a standard -110 sportsbook bet

ESPN_PATH = {"NBA": "basketball/nba", "NFL": "football/nfl",
             "CFB": "football/college-football", "CBB": "basketball/mens-college-basketball"}
ESPN_GROUPS = {"CFB": "80", "CBB": "50"}   # FBS, Division I
SEASON_OPEN = {"NBA": (10, 15), "NFL": (9, 1), "CFB": (8, 20), "CBB": (11, 1)}
SEASON_CLOSE = {"NBA": (6, 25), "NFL": (2, 15), "CFB": (1, 25), "CBB": (4, 10)}
MARGIN_SD = {"NBA": 12.5, "NFL": 13.5, "CFB": 16.0, "CBB": 10.5}
TOTAL_SD = {"NBA": 18.0, "NFL": 13.5, "CFB": 17.0, "CBB": 15.0}
HALF_LIFE_DAYS = {"NBA": 45, "NFL": 120, "CFB": 120, "CBB": 45}
RIDGE_ALPHA = {"NBA": 3.0, "NFL": 3.0, "CFB": 3.0, "CBB": 3.0}
SPLIT_CAP = {"NBA": 2.5, "NFL": 2.0, "CFB": 3.0, "CBB": 3.0}    # max team home/road tweak, pts
EDGE_TO_FLAG = {"NBA": 3.0, "NFL": 2.5, "CFB": 4.0, "CBB": 3.0}  # points vs the line
OUTDOOR_SPORTS = {"NFL", "CFB"}

# Skip a player whose team has played this many games in a row without him
INACTIVE_GAMES = 2
# On-and-off players (injury management, rest): sat out this many of his team's last 5 games, even if
# he played the most recent one, = skipped unless the injury report says he's fully available.
SPOTTY_GAMES = (3, 5)
# "No recent role": he's been playing, but barely used — e.g. an NFL backup who only covers kicks shows up in
# the stats with 0 touches, so the app doesn't call it a DNP. A line posted on someone like that usually
# means his role is changing (a player ahead of him is hurt, a promotion) — news the model can't see, since
# all it has is the zeros, so it would call a confident UNDER on exactly the wrong guy. Those get skipped.
# Football: under 2 touches (targets + carries + pass attempts) a game over his last 4, or 0 in this stat in
# each of his last 4 with under 5 touches a game (TD / INT props excepted — 0s are normal for starters).
# Basketball: under 8 minutes a game over his last 4.
NO_ROLE_GAMES = 4
NO_ROLE_TOUCHES = 2.0
NO_ROLE_ZERO_TOUCHES = 5.0
NO_ROLE_MINUTES = 8.0
ZERO_OK_STATS = {"PASS_TD", "RUSH_TD", "REC_TD", "INT"}

# Guardrails so adjustments can't run away from the model
TEAMMATE_CAP = (0.88, 1.25)    # all teammates-out effects combined (college; NBA/NFL use LINEUP_CAP).
#   Was 0.95–1.12 and sat INSIDE the combined cap, so a college star sitting could add at most +12% — and
#   less once other factors used the room. Each teammate's effect is already shrunk by how many games it's
#   measured on (n / (n + 10)), which is the real small-sample protection, so the cap only stops extremes.
# A line far ABOVE his recent numbers is the sportsbook telling you his role grew (a teammate out, a
# promotion). If the model still says UNDER, it's missing that news — so it's not recommended.
LINE_JUMP = {"NFL": (1.5, {"RUSH_YDS": 12, "REC_YDS": 12, "RUSH_REC_YDS": 15, "PASS_YDS": 40, "REC": 1.5,
                           "RUSH_ATT": 3, "TARGETS": 2, "PASS_ATT": 5, "COMP": 4}, 4),
             "CFB": (1.5, {"RUSH_YDS": 15, "REC_YDS": 15, "RUSH_REC_YDS": 18, "PASS_YDS": 50, "REC": 1.5,
                           "RUSH_ATT": 3}, 4),
             "NBA": (1.35, {"PTS": 4, "REB": 2, "AST": 2, "PRA": 6, "PR": 5, "PA": 5, "RA": 3, "3PM": 1}, 5),
             "CBB": (1.35, {"PTS": 4, "REB": 2, "AST": 2, "PRA": 6, "PR": 5, "PA": 5, "RA": 3, "3PM": 1}, 5)}
TOTAL_ADJ_CAP = {"NBA": (0.87, 1.13), "CBB": (0.87, 1.13),   # everything combined — the STARTING cap;
                 "NFL": (0.70, 1.30), "CFB": (0.70, 1.30)}    # it moves on its own (see learned_cap)
# The combined cap learns from graded props: when a prop's adjustments got cut by the cap and the result
# landed past the capped projection in the direction the adjustments pointed (the cap was in the way),
# that side of the cap widens; when the full adjustment would have overshot, it narrows. Needs CAP_LEARN_MIN
# capped props on a side, moves CAP_STEP per day at most, and never goes past CAP_HARD.
CAP_LEARN_MIN = 25
CAP_STEP = 0.04
CAP_HARD = (0.55, 1.50)

# ---------------------------------------------------------------- 2026-12-06 ACCURACY PATCH
# Every number below was measured on REAL games before it went in: ~14,000 NBA props from the
# 2025-26 season, ~6,000 college hoops player-games, ~3,500 NFL props from 2025-26, and every NFL game
# since 1999 with a closing line (box scores: sportsdataverse / nflverse, the same ESPN numbers
# the app reads).
MODEL_GEN = 3   # bumped whenever the projection math changes. The self-learning (over/under lean,
                # per-stat bias) only learns from props graded with the SAME math, so old corrections
                # can't double-correct things this version already fixes.

# Recent-form projection = his expected minutes (football: touches) × his production per minute.
# (half-life of minutes, half-life of production) in games: a game that many games ago counts half.
# Production is also weighted by minutes played (a 34-minute game says more than a 6-minute one).
# NBA 2025-26: cut the typical miss 1.4–2.4% in every stat vs the old blend; college hoops 0.5–1%.
FORM_HALF_LIFE = {"NBA": (4, 18), "CBB": (4, 18), "NFL": (3, 10), "CFB": (3, 10)}
FORM_WEIGHT = {"NBA": 0.75, "CBB": 0.75, "NFL": 0.75, "CFB": 0.75}   # the old blend keeps the rest
# Football is different by position (2025-26 NFL): a running back's carries × yards-per-touch works
# best, but for QBs and receivers a plain recent-games average (half-life FOOTBALL_EWMA games) beat
# touches × rate — passing and targets swing too much game to game for a per-touch rate to help.
FOOTBALL_RATE_STATS = {"RUSH_YDS", "RUSH_ATT", "RUSH_TD", "RUSH_REC_YDS"}
FOOTBALL_EWMA = 5
# NFL projections ran a little high for everyone (actual ÷ projection 0.95–0.99 by stat, the old
# projection too — players get hurt mid-game, hot stretches cool off). Half of it is taken off:
FOOTBALL_LEVEL = {"COMP": 0.975, "PASS_ATT": 0.985, "PASS_YDS": 0.988, "REC": 0.98, "REC_YDS": 0.994,
                  "RUSH_ATT": 0.98, "RUSH_REC_YDS": 0.986, "RUSH_YDS": 0.976, "TARGETS": 0.98,
                  "PASS_RUSH_YDS": 0.988}

# How much a player's number swings around his projection. League-wide: miss² ≈ a·proj + b·proj²
# (maximum-likelihood fit per stat on real games); his own recent misses take over as he piles up
# games (SPREAD_PRIOR_GAMES = how many of his games count as much as the league-wide number).
SPREAD_PRIOR_GAMES = 40
VAR_FIT = {"PTS": (3.64, 0.0), "REB": (1.47, 0.0), "AST": (1.25, 0.042), "3PM": (1.23, 0.0),
           "PRA": (3.79, 0.0), "PR": (3.66, 0.0), "PA": (3.70, 0.0), "RA": (1.76, 0.0),
           "STL": (1.05, 0.0), "BLK": (1.20, 0.0), "STOCKS": (1.23, 0.0), "TOV": (1.08, 0.0)}
VAR_DEFAULT = (1.5, 0.0)
NFL_VAR_FIT = {"COMP": (2.62, 0.0), "PASS_ATT": (3.51, 0.0), "PASS_YDS": (35.4, 0.0), "REC": (1.44, 0.0),
               "REC_YDS": (22.7, 0.0), "RUSH_ATT": (2.30, 0.0), "RUSH_REC_YDS": (23.3, 0.0),
               "RUSH_YDS": (22.3, 0.0), "TARGETS": (1.8, 0.0), "PASS_TD": (1.1, 0.0), "INT": (1.0, 0.0),
               "RUSH_TD": (1.0, 0.0), "REC_TD": (1.0, 0.0), "PASS_RUSH_YDS": (36.0, 0.0)}
NFL_VAR_DEFAULT = (2.0, 0.0)
# Shape of the outcome: rushing and receiving yards are lopsided (lots of short days, a few huge
# ones) — a skewed count curve called the line far better than the bell curve on 2025-26 NFL games
# (rushing yards: error 0.247 → 0.234 at the line). Passing stats and basketball stay on the bell curve
# (they tested better that way).
SKEWED_STATS = {"RUSH_YDS", "RUSH_ATT", "RUSH_REC_YDS", "REC_YDS"}
# NFL matchup (defense vs his position) and game script, re-measured on 2025-26:
NFL_MATCHUP_K = 0.3                 # was 0.5 — the real effect is about a third of the gap
# Football: Vegas implied team total vs his team's usual scoring, per stat. Measured on ~90,000 NFL player
# games 2012-25 on top of the projection, game script, matchup and weather; fit on 2012-22 and judged on
# 2023-25 it beat the old flat 0.3 (misses down on passing / receiving / rushing yards). Yards barely follow
# the team total (his own recent numbers already carry most of it), TDs follow it hard, and rushing yards
# DO follow it (they used to ignore it). Re-tuning the matchup at the same time did worse → left at 0.3.
# Not testable here (kept at the old 0.3): receiving / rushing TD props.
FOOTBALL_VEGAS_K = {"PASS_YDS": 0.08, "PASS_RUSH_YDS": 0.08, "PASS_TD": 0.5, "REC": 0.02, "TARGETS": 0.02,
                    "REC_YDS": 0.10, "RUSH_YDS": 0.15, "RUSH_REC_YDS": 0.16, "REC_TD": 0.3, "RUSH_TD": 0.3}
SCRIPT_PER_7 = {"PASS_ATT": -0.035, "COMP": -0.03, "PASS_YDS": -0.01, "RUSH_ATT": 0.02, "RUSH_YDS": 0.02,
                "RUSH_REC_YDS": 0.01, "RUSH_TD": 0.02}   # per 7 points his team is favored by

# Teammates in / out (basketball). Measured on 2025-26: when regulars who'd been playing are ruled
# out, everyone left gets more (+15% points on average when ~45 minutes of regulars sit); when a
# regular RETURNS after missing his teammates' recent games, their numbers dip (−6% points, −10%
# rebounds). Effect = exp(β × minutes that changed ÷ team minutes), per stat:
LINEUP_OUT = {"PTS": 0.85, "PR": 0.85, "PA": 0.85, "PRA": 0.85, "AST": 0.75, "REB": 0.65, "RA": 0.72,
              "3PM": 0.55, "TOV": 0.75, "STL": 0.3, "BLK": 0.3, "STOCKS": 0.3}
LINEUP_BACK = {"PTS": 0.35, "PR": 0.35, "PA": 0.35, "PRA": 0.35, "AST": 0.3, "REB": 0.5, "RA": 0.4,
               "3PM": 0.3, "TOV": 0.3, "STL": 0.1, "BLK": 0.1, "STOCKS": 0.1}
LINEUP_CAP = (0.80, 1.30)      # roster changes are the biggest real effect — own, wider cap
TEAM_MINUTES = {"NBA": 240.0, "CBB": 200.0}
LINEUP_MIN_MPG = 12            # only rotation players count
PLAY_CHANCE = {"out": 0.0, "injured reserve": 0.0, "suspension": 0.0, "doubtful": 0.1,
               "questionable": 0.5, "game-time decision": 0.5, "day-to-day": 0.65, "probable": 0.9,
               "available": 1.0, "active": 1.0}
# Basketball game picks: points a team loses per point-per-game of a regular listed out, × how much
# he's been in their recent games (2025-26 replay of the team ratings: explained ~50% more of the
# misses than the old 35%-of-ppg-capped-at-4 rule; players RETURNING didn't move team results).
INJ_PPG_SHARE = 0.18
INJ_TEAM_CAP = 12.0
# Matchup (basketball): what the opponent allows per game in THIS stat as a whole team, vs the league.
# Re-tested 2026-12-06: the whole-team number predicted 2–4× better than 'allows X to his position'
# (positions on ESPN are coarse and the split is noisy), and it kept its strength next to a
# Vegas-style team total. Strength per stat (measured 1.6 points / 1.3–1.45 combos / 0.9 assists /
# 0.8 rebounds / 0.4 threes / 1.2 steals+blocks, turnovers — taken a bit below to be safe):
MATCHUP_K = {"PTS": 1.2, "PR": 1.1, "PA": 1.1, "PRA": 1.0, "REB": 0.6, "AST": 0.7, "RA": 0.6,
             "3PM": 0.35, "STL": 0.9, "BLK": 0.9, "STOCKS": 1.0, "TOV": 0.9}
MATCHUP_VEGAS_SHARE = 0.5   # scoring stats with a Vegas team total: half (Vegas already prices the defense)
MATCHUP_CAP = (0.88, 1.12)
# NFL teammates in / out (2023-26, on top of the new projection): targets and carries a regular frees
# up when he's ruled out (or takes back when he returns), as a share of a team's ~33 targets / ~26
# carries a game. Effect = exp(Σ β × share). WR1 out (8 targets/g) → WR2 catches ~+13%; RB1 out (16
# carries/g) → RB2 carries ~+45%; receivers out → their QB's passing yards ~−7%.
#                   (freed targets, returning targets, freed carries, returning carries)
NFL_LINEUP = {"WR:REC": (0.5, -0.35, 0, 0), "WR:TARGETS": (0.5, -0.35, 0, 0), "WR:REC_YDS": (0.45, -0.37, 0, 0),
              "TE:REC": (0.3, -0.45, 0, 0), "TE:TARGETS": (0.3, -0.45, 0, 0), "TE:REC_YDS": (0.3, -0.35, 0, 0),
              "RB:RUSH_ATT": (0, 0, 0.6, -0.7), "RB:RUSH_YDS": (0.2, 0, 0.42, -0.73),
              "RB:RUSH_REC_YDS": (0.18, 0, 0.4, -0.6), "RB:REC": (0, 0, 0.38, -0.24), "RB:TARGETS": (0, 0, 0.38, -0.24),
              "QB:COMP": (-0.25, 0, 0, 0), "QB:PASS_ATT": (-0.2, 0, 0, 0), "QB:PASS_YDS": (-0.29, 0, 0, -0.19),
              "QB:PASS_TD": (-0.35, 0, 0, 0), "QB:PASS_RUSH_YDS": (-0.25, 0, 0, -0.15)}
NFL_LINEUP_CAP = (0.65, 1.6)
NFL_TEAM_TARGETS, NFL_TEAM_CARRIES = 33.0, 26.0
NFL_PLAY_CHANCE = {"out": 0.0, "injured reserve": 0.0, "suspension": 0.0, "physically unable": 0.0,
                   "doubtful": 0.1, "questionable": 0.75, "probable": 0.95, "day-to-day": 0.8, "active": 1.0}
# NFL usage trend (snap / target / air-yards share, last 3 games vs his season) on top of the new
# projection, measured 2023-26: a QB whose snaps fell keeps falling (≈1.7× the old effect); for backs
# and receivers the recent-games projection already has most of it.
USAGE_TREND_K = {"QB": 1.6, "RB": 0.4, "WR": 0.15, "TE": 0.15}
# NBA back-to-backs: players who DO suit up on the 2nd night scored/rebounded as usual in 2025-26
# (the tired ones rest instead), so there's no longer a back-to-back cut. Rest shows up as a reason.

# NFL final margins pile up on 3 and 7 (and 10, 14, 6…). Fit on every game since 1999 with a closing
# spread: chance of each margin ∝ normal(location, NFL_KEY_SD) × weight of |margin|, with the location
# set so the fair line splits 50/50 (that's how the market's number behaves). Scores real results far
# better than the plain bell curve (log score −3.82 vs −3.96 per game since 2015) and prices half-points
# around key numbers: a team that should win by exactly 3 covers −3.5 only ~45.5% (bell curve: 48.5%).
# It still slightly UNDER-states how often games land exactly on 7 and 10, so it's on the careful side.
NFL_KEY_SD = 13.2
NFL_KEY_W = (0.083, 0.793, 0.790, 2.981, 0.976, 0.733, 1.253, 1.925, 0.829, 0.362, 1.307, 0.581, 0.435,
             0.751, 1.423, 0.472, 0.702, 1.269, 0.881, 0.534, 0.957, 1.269, 0.644, 0.730, 1.347, 0.934,
             0.852, 1.080, 1.293, 0.868, 0.877, 1.291, 0.954, 0.848, 1.099, 1.185, 0.827, 1.051, 1.275,
             0.885, 0.942, 1.029, 0.953, 0.903, 0.877, 0.959)

# NFL starting QB out: what the closing spread did when a team's main QB didn't start (2013-26,
# 927 backup starts): about 2.6 points on average — more for a good starter, less with a decent
# backup. Points lost = QB_BASE + QB_MAIN × (his EPA/play − avg) − QB_BACKUP × (backup's − avg).
QB_BASE, QB_MAIN, QB_BACKUP, QB_AVG = 1.76, 9.92, 16.73, 0.041
QB_PRIOR_PLAYS, QB_PRIOR_EPA = 250.0, -0.02     # a QB's EPA/play is pulled toward a generic starter

FEATURES = ["avg_last5", "avg_last10", "avg_season", "usage_last5", "usage_season",
            "rest_days", "home", "opp_str"]

# Abbreviations differ between NBA.com / nflverse and ESPN — map to ESPN's
TO_ESPN = {"GSW": "GS", "NYK": "NY", "SAS": "SA", "NOP": "NO", "UTA": "UTAH",
           "WAS": "WSH", "LA": "LAR", "JAC": "JAX", "PHO": "PHX"}
ESPN_TO_NBA = {"GS": "GSW", "NY": "NYK", "SA": "SAS", "NO": "NOP", "UTAH": "UTA", "WSH": "WAS"}
ESPN_TO_NFLV = {"WSH": "WAS", "LAR": "LA"}

_cache = {}
_VOLATILE = {"sched", "allowed_rank", "nfl", "profile", "results", "allowed_name", "nba_log", "nba_opp"}
_MEM = {"cleared": time.time()}


def fresh_memory(max_age_hours=1.0, force=False):
    """In-memory copies of things that change (schedules, results, weekly NFL stats) expire
    after an hour, so leaving the app open overnight still gives fresh numbers in the morning.
    Finished box scores never change, so they stay."""
    if force or time.time() - _MEM["cleared"] > max_age_hours * 3600:
        with _LOCK:
            for k in [k for k in list(_cache) if isinstance(k, tuple) and k and k[0] in _VOLATILE]:
                _cache.pop(k, None)
            _MEM["cleared"] = time.time()


# ========================================================== UTILITIES =====

def _num(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else np.nan
    except (TypeError, ValueError):
        return np.nan


def _day(date=None):
    if date:
        return pd.Timestamp(date).normalize()
    # ESPN dates games in US Eastern time; Colab's clock is UTC, which would roll
    # "today" over to tomorrow during evening games.
    return pd.Timestamp.now(tz="America/New_York").tz_localize(None).normalize()


def _season_start(date=None):
    d = _day(date)
    return d.year if d.month >= 8 else d.year - 1


def _retry(fn, tries=3, pause=0.6):
    for attempt in range(tries):
        try:
            out = fn()
            time.sleep(pause)
            return out
        except Exception as err:  # noqa: BLE001
            if attempt == tries - 1:
                raise RuntimeError(f"Data request failed: {err}") from err
            time.sleep(2 * (attempt + 1))


# ----- storage: everything lives in ONE folder. In Colab with Drive connected
# that's  My Drive/Pythia  (or My Drive/SportsEdge if you used the older version —
# it keeps using that folder so nothing is lost).

def data_dir():
    drive = "/content/drive/MyDrive"
    env = os.environ.get("PYTHIA_DIR") or os.environ.get("SPORTS_EDGE_DIR")
    if env:
        base = env
    elif os.environ.get("SPACE_ID") and os.path.isdir("/data") and os.access("/data", os.W_OK):
        old = "/data/SportsEdge"            # Hugging Face persistent storage, if you add it
        base = old if os.path.isdir(old) else "/data/Pythia"
    elif os.path.isdir(drive):
        old = os.path.join(drive, "SportsEdge")
        base = old if os.path.isdir(old) else os.path.join(drive, "Pythia")
    else:
        base = "pythia_data"
    os.makedirs(base, exist_ok=True)
    return base


# ----- Hugging Face sync: when hosted, your data lives in a PRIVATE dataset repo so it
# survives Space restarts. Set two secrets on the Space: HF_TOKEN (a write token) and
# PYTHIA_DATASET (e.g. "yourname/pythia-data"; the older name SE_DATASET works too).
# Downloaded game data isn't synced — it re-downloads after a restart.

_SYNC = {"dirty": False, "thread": None, "status": "off", "last": ""}


def _dataset_name():
    return os.environ.get("PYTHIA_DATASET") or os.environ.get("SE_DATASET")


def _sync_cfg():
    tok, repo = os.environ.get("HF_TOKEN"), _dataset_name()
    return (tok, repo) if tok and repo else None


def check_hf_token():
    """Plain-English check of the HF_TOKEN / PYTHIA_DATASET secrets. Raises with the exact problem."""
    cfg = _sync_cfg()
    if not cfg:
        raise RuntimeError("✋ The HF_TOKEN or PYTHIA_DATASET secret is missing on the Space.")
    tok = cfg[0]
    if tok != tok.strip() or tok.strip().strip('"\'') != tok.strip():
        raise RuntimeError("✋ The HF_TOKEN secret has spaces or quote marks around it — paste just the hf_… code.")
    if not tok.startswith("hf_"):
        raise RuntimeError("✋ The HF_TOKEN secret doesn't start with hf_ — it isn't a Hugging Face access token.")
    if "…" in tok or "..." in tok or len(tok) < 30:
        raise RuntimeError("✋ The HF_TOKEN secret is cut off (the tokens page only shows part of an old token). "
                           "Create a NEW write token and paste the whole thing right after creating it.")
    from huggingface_hub import HfApi
    ok = _SYNC.get("token_ok")
    if ok and ok[0] == tok and time.time() - ok[1] < 6 * 3600:   # checked recently — don't spam whoami
        return ok[2]
    try:
        who = HfApi(token=tok).whoami()
    except Exception as err:  # noqa: BLE001
        raise RuntimeError("✋ Hugging Face says this token isn't valid (it may have been deleted, refreshed, or "
                           f"copied wrong). Make a new WRITE token and replace the HF_TOKEN secret. [{str(err)[:80]}]")
    user = who.get("name", "?")
    role = ((who.get("auth") or {}).get("accessToken") or {}).get("role")
    if role == "read":
        raise RuntimeError(f"✋ The token works (you're {user}) but it's READ-only. Make a WRITE token.")
    ns = cfg[1].split("/")[0]
    orgs = [o.get("name") for o in who.get("orgs", []) or []]
    if ns != user and ns not in orgs:
        raise RuntimeError(f"✋ PYTHIA_DATASET starts with '{ns}', but your Hugging Face username is '{user}'. "
                           f"Change the secret to {user}/pythia-data (capital letters must match).")
    msg = f"✅ Token works — you're {user} ({role or 'access'} token), saving to {cfg[1]}."
    _SYNC["token_ok"] = (tok, time.time(), msg)
    return msg


def pull_data():
    cfg = _sync_cfg()
    if not cfg:
        return "Sync is off (no HF_TOKEN / PYTHIA_DATASET)."
    try:
        from huggingface_hub import HfApi, snapshot_download
        HfApi(token=cfg[0]).create_repo(cfg[1], repo_type="dataset", private=True, exist_ok=True)
        snapshot_download(repo_id=cfg[1], repo_type="dataset", token=cfg[0], local_dir=data_dir(),
                          allow_patterns=["*.csv", "*.json", "board/*.csv", "*.pkl"])
        _SYNC["status"] = "on"
        extra = ""
        try:
            extra = restore_cache_remote()
        except Exception as err:  # noqa: BLE001
            extra = f" (saved games not restored: {str(err)[:60]})"
        return f"Loaded your saved data from {cfg[1]}.{extra}"
    except Exception as err:  # noqa: BLE001
        _SYNC["status"] = f"error: {str(err)[:80]}"
        return f"Couldn't load saved data: {err}"


def push_data():
    cfg = _sync_cfg()
    if not cfg:
        return ("Online backup is off — add the HF_TOKEN and PYTHIA_DATASET secrets on your Space "
                "(Settings → Variables and secrets), then restart it.")
    from huggingface_hub import HfApi
    if "/" not in cfg[1]:
        raise RuntimeError(f"PYTHIA_DATASET should look like yourname/pythia-data (it's '{cfg[1]}')")
    api = HfApi(token=cfg[0])
    check_hf_token()
    api.create_repo(cfg[1], repo_type="dataset", private=True, exist_ok=True)
    api.upload_folder(folder_path=data_dir(), repo_id=cfg[1], repo_type="dataset",
                                      ignore_patterns=["cache/*", "*.tmp", "*.zip", "*.tar.gz"],
                                      commit_message="Pythia sync")
    _SYNC["dirty"] = False
    _SYNC["last"] = pd.Timestamp.now(tz="America/New_York").strftime("%b %d %I:%M %p")
    return f"Saved to {cfg[1]} at {_SYNC['last']}."


def _sync_loop():
    while True:
        time.sleep(45)
        if _SYNC["dirty"]:
            try:
                push_data()
                _SYNC["status"] = "on"
            except Exception as err:  # noqa: BLE001
                _SYNC["status"] = f"error: {str(err)[:80]}"


def _mark_dirty():
    """Something in the storage folder changed — upload it soon (hosted mode only)."""
    if not _sync_cfg():
        return
    _SYNC["dirty"] = True
    if _SYNC["thread"] is None or not _SYNC["thread"].is_alive():
        _SYNC["thread"] = threading.Thread(target=_sync_loop, daemon=True)
        _SYNC["thread"].start()


# ----- download cache. Thousands of small files on Google Drive are slow to write and
# slow to read back, so in Colab downloads go to the fast local disk and get packed
# into ONE file on Drive (games_cache.tar.gz) every 5 minutes and after each scan.
# A new Colab session unpacks it, so finished games are never downloaded twice.

_CACHE = {"dir": None, "saved_n": -1, "thread": None, "restored": False}
_CACHE_LOCK = threading.RLock()
_CACHE_SAVE_LOCK = threading.Lock()
NET = {"fetches": 0}          # live count of downloads (shown on the progress bar)
LOCAL_CACHE = "/content/pythia_cache"
ARCHIVE_NAME = "games_cache.tar.gz"


def _in_colab():
    return CACHE_DIR is None and os.path.isdir("/content") and not os.environ.get("SPACE_ID")


def _drive_ready():
    return os.path.abspath(data_dir()).startswith("/content/drive/")


def cache_dir():
    if CACHE_DIR:
        os.makedirs(CACHE_DIR, exist_ok=True)
        return CACHE_DIR
    if not _in_colab():
        d = os.path.join(data_dir(), "cache")
        os.makedirs(d, exist_ok=True)
        return d
    # Colab: always the fast local disk; once Drive is connected, unpack saved games
    # from it (one time) and start packing new ones back every 5 minutes
    if _CACHE["restored"] or not _drive_ready():
        os.makedirs(LOCAL_CACHE, exist_ok=True)
        _CACHE["dir"] = LOCAL_CACHE
        return LOCAL_CACHE
    with _CACHE_LOCK:
        if not _CACHE["restored"]:
            os.makedirs(LOCAL_CACHE, exist_ok=True)
            try:
                _restore_cache(LOCAL_CACHE)
            except Exception as err:  # noqa: BLE001
                print(f"(couldn't unpack saved games: {err} — they'll re-download)")
            _CACHE["saved_n"] = len([f for f in os.listdir(LOCAL_CACHE) if f.endswith(".json")])
            _CACHE["dir"] = LOCAL_CACHE
            _CACHE["thread"] = threading.Thread(target=_cache_save_loop, daemon=True)
            _CACHE["thread"].start()
            _CACHE["restored"] = True
    return LOCAL_CACHE


def _restore_cache(local):
    import shutil
    import tarfile
    arch = os.path.join(data_dir(), ARCHIVE_NAME)
    if os.path.exists(arch):
        print("Unpacking your saved games from Drive (a few seconds)...")
        with tarfile.open(arch, "r:gz") as tf:
            members = [m for m in tf.getmembers()
                       if m.isfile() and "/" not in m.name and "\\" not in m.name and ".." not in m.name]
            try:
                tf.extractall(local, members=members, filter="data")
            except TypeError:   # older Python without the filter option
                tf.extractall(local, members=members)
    old = os.path.join(data_dir(), "cache")      # the older one-file-per-game folder
    if os.path.isdir(old):
        names = [f for f in os.listdir(old)
                 if f.endswith(".json") and not os.path.exists(os.path.join(local, f))]
        if names:
            print(f"Moving {len(names)} saved downloads off Drive to the fast disk "
                  "(one time only, a minute or two)...")
            _parallel(lambda f: shutil.copy2(os.path.join(old, f), os.path.join(local, f)), names, workers=16)


# ----- Hugging Face: downloaded games are packed into ONE file in your private dataset
# (every 30 min and after scans, only when 50+ new files came in), and unpacked when the
# Space starts — so a restart or a nap doesn't mean re-downloading the season.
CACHE_REMOTE = "games_cache.tar.gz"
_RCACHE = {"last": 0.0, "n": -1, "thread": None}


def _hosted_sync():
    return bool(os.environ.get("SPACE_ID")) and _sync_cfg() is not None


def _extract_cache(arch, local):
    import tarfile
    with tarfile.open(arch, "r:gz") as tf:
        members = [m for m in tf.getmembers()
                   if m.isfile() and "/" not in m.name and "\\" not in m.name and ".." not in m.name]
        try:
            tf.extractall(local, members=members, filter="data")
        except TypeError:
            tf.extractall(local, members=members)
    return len(members)


def restore_cache_remote():
    if not _hosted_sync():
        return ""
    import tempfile
    from huggingface_hub import hf_hub_download
    tok, repo = _sync_cfg()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            arch = hf_hub_download(repo_id=repo, filename=CACHE_REMOTE, repo_type="dataset", token=tok,
                                   local_dir=tmp)
        except Exception:  # noqa: BLE001
            return " (no saved games yet — they'll be saved after your first scan)"
        n = _extract_cache(arch, cache_dir())
    _RCACHE.update(n=len([f for f in os.listdir(cache_dir()) if f.endswith(".json")]), last=time.time())
    return f" Restored {n:,} saved game files."


def save_cache_remote(force=False):
    if not _hosted_sync():
        return "Online backup is off — saved games stay on this Space until it restarts."
    import tarfile
    import tempfile
    if not _CACHE_SAVE_LOCK.acquire(blocking=False):
        return "Already saving."
    try:
        d = cache_dir()
        names = [f for f in os.listdir(d) if f.endswith(".json")]
        if not force and (len(names) - max(_RCACHE["n"], 0) < 50 or time.time() - _RCACHE["last"] < 1800):
            return "Saved games are up to date."
        from huggingface_hub import HfApi
        tok, repo = _sync_cfg()
        api = HfApi(token=tok)
        with tempfile.TemporaryDirectory() as tmp:
            arch = os.path.join(tmp, CACHE_REMOTE)
            with tarfile.open(arch, "w:gz", compresslevel=6) as tf:
                for f in names:
                    try:
                        tf.add(os.path.join(d, f), arcname=f)
                    except OSError:
                        pass
            size = os.path.getsize(arch)
            api.create_repo(repo, repo_type="dataset", private=True, exist_ok=True)
            api.upload_file(path_or_fileobj=arch, path_in_repo=CACHE_REMOTE, repo_id=repo,
                            repo_type="dataset", commit_message="Pythia saved games")
        try:   # old copies of the big file would pile up in the dataset's history — drop them
            api.super_squash_history(repo_id=repo, repo_type="dataset")
        except Exception:  # noqa: BLE001
            pass
        _RCACHE.update(n=len(names), last=time.time())
        return f"Saved {len(names):,} game files ({size / 1e6:.0f} MB) to your private dataset."
    finally:
        _CACHE_SAVE_LOCK.release()


def _remote_cache_loop():
    while True:
        time.sleep(1800)
        try:
            save_cache_remote()
        except Exception:  # noqa: BLE001
            pass


def save_cache(force=False):
    """Pack the local download cache into one file on Drive. Safe to call any time."""
    if _hosted_sync():
        return save_cache_remote(force)
    if not _CACHE["restored"]:
        return "Downloads are stored directly — nothing to pack."
    import shutil
    import tarfile
    if not _CACHE_SAVE_LOCK.acquire(blocking=False):
        return "Already saving."
    try:
        local = _CACHE["dir"]
        names = [f for f in os.listdir(local) if f.endswith(".json")]
        if not force and len(names) == _CACHE["saved_n"]:
            return "Saved games are up to date."
        tmp = local.rstrip("/") + ".tar.gz.tmp"
        with tarfile.open(tmp, "w:gz", compresslevel=3) as tf:
            for f in names:
                try:
                    tf.add(os.path.join(local, f), arcname=f)
                except OSError:
                    pass
        dest = os.path.join(data_dir(), ARCHIVE_NAME)
        shutil.copyfile(tmp, dest + ".tmp")
        os.replace(dest + ".tmp", dest)
        os.remove(tmp)
        _CACHE["saved_n"] = len(names)
        old = os.path.join(data_dir(), "cache")
        if os.path.isdir(old):   # everything in it is now inside the packed file
            threading.Thread(target=shutil.rmtree, args=(old, True), daemon=True).start()
        return f"Packed {len(names)} downloads into {ARCHIVE_NAME} on Drive."
    finally:
        _CACHE_SAVE_LOCK.release()


def _cache_save_loop():
    while True:
        time.sleep(300)
        try:
            save_cache()
        except Exception:  # noqa: BLE001
            pass


# ----- updates: the newest version lives on GitHub. Checking downloads only the file.

def _ver_tuple(v):
    try:
        return tuple(int(x) for x in str(v).strip().split("."))
    except ValueError:
        return (0,)


def _update_url():
    """The newest pythia.py, pinned to GitHub's latest commit — a pinned address can't be served
    stale from GitHub's cache (the plain branch address can lag a push by ~5 minutes)."""
    import requests
    try:
        r = requests.get(f"https://api.github.com/repos/{UPDATE_REPO}/commits/{UPDATE_BRANCH}",
                         headers={"Accept": "application/vnd.github.sha"}, timeout=10)
        sha = r.text.strip() if r.ok else ""
        if len(sha) == 40 and all(c in "0123456789abcdef" for c in sha):
            return f"https://raw.githubusercontent.com/{UPDATE_REPO}/{sha}/pythia.py"
    except Exception:  # noqa: BLE001
        pass
    return f"https://raw.githubusercontent.com/{UPDATE_REPO}/{UPDATE_BRANCH}/pythia.py"


def latest_version():
    """(version, source text) of the newest pythia.py on GitHub."""
    import re
    import requests
    if "OWNER/" in UPDATE_REPO:
        raise RuntimeError("Updates aren't set up yet (no GitHub repo named).")
    r = requests.get(_update_url(), params={"nocache": int(time.time())}, timeout=20,
                     headers={"Cache-Control": "no-cache"})
    if r.status_code == 404:
        raise RuntimeError(f"no pythia.py found at github.com/{UPDATE_REPO} (is the repo public?)")
    r.raise_for_status()
    m = re.search(r'^VERSION = "([0-9.]+)"', r.text, re.M)
    if not m:
        raise RuntimeError("The file on GitHub doesn't look right — not updating.")
    return m.group(1), r.text


def check_for_update():
    """Plain-language status: up to date, or a newer version is ready."""
    try:
        v, _ = latest_version()
    except Exception as err:  # noqa: BLE001
        return False, f"Couldn't check for updates: {str(err)[:120]}"
    if _ver_tuple(v) > _ver_tuple(VERSION):
        return True, f"🔔 Version {v} is ready (you have {VERSION})."
    return False, f"✅ You're on the newest version ({VERSION})."


def install_update():
    """Download the newest pythia.py over this one (after checking it's a real, complete
    file), then restart where possible. Your picks and settings are never touched."""
    try:
        v, text = latest_version()
    except Exception as err:  # noqa: BLE001
        return f"Couldn't download the update: {str(err)[:120]}"
    if _ver_tuple(v) <= _ver_tuple(VERSION):
        return f"✅ Already on the newest version ({VERSION})."
    try:
        compile(text, "pythia.py", "exec")
    except SyntaxError as err:
        return f"The downloaded file is broken ({err}) — kept your current version."
    if "def launch_app" not in text:
        return "The downloaded file is incomplete — kept your current version."
    here = globals().get("__file__") or "pythia.py"
    if not str(here).endswith(".py"):
        here = "pythia.py"
    tmp = here + ".new"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, here)
    try:
        save_cache()
    except Exception:  # noqa: BLE001
        pass
    space = os.environ.get("SPACE_ID")
    if space and os.environ.get("HF_TOKEN"):
        def restart():
            time.sleep(3)
            try:
                if _sync_cfg():
                    push_data()
            except Exception:  # noqa: BLE001
                pass
            try:
                from huggingface_hub import HfApi
                HfApi(token=os.environ["HF_TOKEN"]).restart_space(space)
            except Exception as err:  # noqa: BLE001
                log_error("restarting after an update", err)
        threading.Thread(target=restart, daemon=True).start()
        return (f"✅ Installed version {v}. The app is restarting — reload this page in about a minute. "
                "(The Space must use a write token for this; if it doesn't come back, use "
                "Settings → Restart this Space on Hugging Face.)")
    if space:
        return f"✅ Downloaded version {v}. Restart the Space (Settings → Restart this Space) to switch over."
    return (f"✅ Downloaded version {v}. In Colab, press ▶ on the cell again to switch over "
            "(no need to restart the session).")


def _store_path(name):
    return os.path.join(data_dir(), name)


def _load_store(name, default):
    try:
        with open(_store_path(name)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _save_store(name, obj):
    with _LOCK:
        tmp = f"{_store_path(name)}.{threading.get_ident()}.tmp"
        with open(tmp, "w") as f:
            json.dump(obj, f)
        os.replace(tmp, _store_path(name))
    _mark_dirty()


DEFAULT_SETTINGS = {"bankroll": 0.0, "max_stake_pct": 3.0, "daily_loss_limit": 0.0,
                    "theme": "#7c3aed", "allow_same_game": False, "daily_ml": False}


def load_saved_keys():
    """Keys typed into Settings are kept in settings.json (your Drive / private dataset)."""
    st = get_settings()
    if st.get("cfbd_key") and not os.environ.get("CFBD_API_KEY"):
        os.environ["CFBD_API_KEY"] = st["cfbd_key"]


def get_settings():
    st = dict(DEFAULT_SETTINGS)
    st.update(_load_store("settings.json", {}))
    return st


def save_settings(**kw):
    st = get_settings()
    st.update({k: v for k, v in kw.items() if v is not None})
    _save_store("settings.json", st)
    return st


def storage_report():
    base = data_dir()
    lines = [f"Storage folder: {os.path.abspath(base)}",
             "  (Google Drive — kept between sessions)" if "/content/drive/" in os.path.abspath(base)
             else "  (this session only — connect Google Drive to keep it)"]
    for name in ("picks.csv", "entries.csv", "payouts.json", "settings.json", "venues.json"):
        path = _store_path(name)
        if os.path.exists(path):
            lines.append(f"  {name:14s} {os.path.getsize(path) / 1024:8.1f} KB")
    cdir = cache_dir()
    files = [os.path.join(cdir, f) for f in os.listdir(cdir)]
    size = sum(os.path.getsize(f) for f in files if os.path.isfile(f))
    lines.append(f"  downloaded data: {len(files)} files, {size / 1e6:.1f} MB (box scores, schedules, odds)")
    if WARM["teams"]:
        lines.append(f"  warm-up ({', '.join(WARM['sports'])}): {WARM['state']}, "
                     f"{WARM['teams_done']} of {WARM['teams']} teams/leagues loaded")
    arch = os.path.join(base, ARCHIVE_NAME)
    if os.path.exists(arch):
        lines.append(f"  {ARCHIVE_NAME}: {os.path.getsize(arch) / 1e6:.1f} MB on Drive "
                     f"(saved games, packed every 5 min and after each scan)")
    return "\n".join(lines)


def clear_cache(keep_finished=True):
    """Delete downloaded data. Finished games never change, so by default only
    short-lived files (today's odds, injuries, schedules) are removed."""
    cdir, n = cache_dir(), 0
    for f in os.listdir(cdir):
        path = os.path.join(cdir, f)
        if keep_finished and time.time() - os.path.getmtime(path) > 2 * 86400:
            continue
        os.remove(path)
        n += 1
    return f"Removed {n} downloaded files."


def backup_zip():
    """Zip the storage folder (without the big download cache) for safekeeping."""
    import zipfile
    out = os.path.join("/tmp" if os.path.isdir("/tmp") else ".", "pythia_backup.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in os.listdir(data_dir()):
            path = _store_path(name)
            if os.path.isfile(path):
                z.write(path, name)
    return out


_CORES = os.cpu_count() or 2
PARALLEL = 8 if _CORES <= 2 else 12             # downloads at once inside one look-up
PROP_WORKERS = int(min(10, max(4, _CORES)))     # props at the same time (4 on 2 cores, 8 on Hugging Face's CPU Upgrade)
_HTTP_SLOTS = threading.BoundedSemaphore(12 if _CORES <= 2 else 20)   # downloads at once overall
_LOCK = threading.RLock()                     # protects shared files/tables between threads


def _parallel(fn, items, workers=PARALLEL):
    """Run fn over items with a thread pool (network-bound). Errors come back as
    exception objects instead of stopping everything."""
    from concurrent.futures import ThreadPoolExecutor
    items = list(items)

    def safe(x):
        try:
            return fn(x)
        except Exception as err:  # noqa: BLE001
            return err
    if len(items) <= 1:
        return [safe(x) for x in items]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(safe, items))


def _cached_json(url, params=None):
    """Read a response that's already on disk — never downloads. None if it isn't saved."""
    key = hashlib.md5((url + json.dumps(params or {}, sort_keys=True)).encode()).hexdigest()
    path = os.path.join(cache_dir(), key + ".json")
    if not os.path.exists(path):
        return None
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return None


SUMMARY_RECHECK_MIN = 10    # an unfinished game page is re-downloaded at most every 10 minutes


def _summary_final(data):
    """True if a saved ESPN game page is from after the final buzzer."""
    if not isinstance(data, dict):
        return False
    comp = ((data.get("header") or {}).get("competitions") or [{}])[0] or {}
    st = (comp.get("status") or {}).get("type") or {}
    if st:
        return bool(st.get("completed")) or st.get("state") == "post"
    # pages saved by old versions without the header: trust them only if they hold real stats
    for tp in (data.get("boxscore") or {}).get("players", []) or []:
        for s_ in tp.get("statistics", []) or []:
            if any(a.get("stats") for a in s_.get("athletes", []) or []):
                return True
    return False


def _get_json(url, params=None, headers=None, ttl_hours=6, tries=3):
    """GET JSON with a disk cache. ttl_hours=None caches forever (finished games)."""
    import requests
    key = hashlib.md5((url + json.dumps(params or {}, sort_keys=True)).encode()).hexdigest()
    path = os.path.join(cache_dir(), key + ".json")
    if ttl_hours != 0 and os.path.exists(path):
        age = time.time() - os.path.getmtime(path)
        if ttl_hours is None or age < ttl_hours * 3600:
            try:
                with open(path) as f:
                    cached = json.load(f)
            except Exception:  # noqa: BLE001 — a half-written file: download again
                cached = None
            # Every lookup of one game page shares this file. The referee/stadium checks save it
            # BEFORE tip-off (no stats in it), so "keep forever" may only trust it once the game
            # in it is final — otherwise grading would read the pre-game copy forever.
            stale = cached is None or (ttl_hours is None and "/summary" in url
                                       and not _summary_final(cached)
                                       and age > SUMMARY_RECHECK_MIN * 60)
            if not stale:
                return cached
    hdrs = {"User-Agent": "Mozilla/5.0"} | (headers or {})
    for attempt in range(tries):
        try:
            with _HTTP_SLOTS:
                r = requests.get(url, params=params, headers=hdrs, timeout=30)
            if r.status_code in (400, 401, 403, 404):
                raise RuntimeError(f"{r.status_code} from {url}")
            r.raise_for_status()
            data = r.json()
            NET["fetches"] += 1
            if "/summary" in url and isinstance(data, dict):
                # keep only what we use — game pages are mostly play-by-play (~85% smaller)
                data = {k: data[k] for k in ("boxscore", "pickcenter", "gameInfo", "header", "injuries")
                        if k in data}
            break
        except RuntimeError:
            raise
        except Exception as err:  # noqa: BLE001
            if attempt == tries - 1:
                raise RuntimeError(f"Request failed: {url}: {err}") from err
            time.sleep(2 * (attempt + 1))
    tmp = f"{path}.{threading.get_ident()}.tmp"
    with open(tmp, "w") as f:
        json.dump(data, f)
    os.replace(tmp, path)
    time.sleep(0.1)
    return data


_NAME_CACHE = {}


def _name_hits(names, name):
    """Plain-Python version of _name_match for short lists (much faster than pandas on a few
    names, and it's called thousands of times in a scan). Same rule: exact first, else
    last name + first initial."""
    key = (tuple(names), name)
    hit = _NAME_CACHE.get(key)
    if hit is not None:
        return hit
    n = name.lower().replace(".", "")
    low = [str(x).lower().replace(".", "") for x in names]
    exact = [x == n for x in low]
    if any(exact):
        hit = exact
    else:
        parts = n.split() or [""]
        hit = [parts[-1] in x and x.startswith(parts[0][:1]) for x in low]
    if len(_NAME_CACHE) > 200000:
        _NAME_CACHE.clear()
    _NAME_CACHE[key] = hit
    return hit


def _name_match(series, name):
    s = series.astype(str).str.lower().str.replace(".", "", regex=False)
    n = name.lower().replace(".", "")
    exact = s == n
    if exact.any():
        return exact
    parts = n.split()
    return s.str.contains(parts[-1], regex=False) & s.str.startswith(parts[0][:1])


def _american_to_prob(ml):
    ml = _num(ml)
    if np.isnan(ml):
        return np.nan
    return -ml / (-ml + 100) if ml < 0 else 100 / (ml + 100)


TEAM_CAL_BY_SPORT = {}     # learned from the automatic daily backtest (see auto_backtest)
GAME_ADJ = {}              # learned game-pick corrections per sport (see learn_from_backtest)
ADJ_PRIOR_GAMES = 300      # games of evidence needed before the replay outweighs the default


CAL_BY_STAT = {}           # prop confidence per kind of stat, learned from graded props
CAL_GROUP_MIN = 40         # graded props of one kind before it gets its own confidence
CAL_GROUP_SHRINK = 60      # ... and how hard that is pulled toward the overall number


def stat_group(stat):
    s_ = str(stat).upper()
    if s_ == "3PM":
        return "3-pointers"
    if s_ in ("PRA", "PR", "PA", "RA"):
        return "combos (P+R+A etc.)"
    if s_ in ("STL", "BLK", "TOV", "STOCKS"):
        return "steals/blocks/turnovers"
    if s_ in ("PTS", "REB", "AST"):
        return {"PTS": "points", "REB": "rebounds", "AST": "assists"}[s_]
    if s_ in ("PASS_TD", "INT"):
        return "TDs/INTs"
    if s_ in ("REC", "PASS_ATT", "COMP", "RUSH_ATT", "TARGETS"):
        return "attempts/catches"
    return "yards"


def _calibrate(p, kind="prop", sport=None, stat=None):
    if kind == "team":
        k = TEAM_CAL_BY_SPORT.get(sport, CALIBRATION_TEAM)
    else:
        k = CAL_BY_STAT.get(stat_group(stat), CALIBRATION) if stat else CALIBRATION
    return 0.5 + (p - 0.5) * k


# =============================================================== ESPN =====

def espn_scoreboard(sport, date):
    d = _day(date)
    params = {"dates": d.strftime("%Y%m%d"), "limit": 1000}
    if sport in ESPN_GROUPS:
        params["groups"] = ESPN_GROUPS[sport]
    finished_day = d < _day() - pd.Timedelta(days=1)
    url = f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_PATH[sport]}/scoreboard"
    return _get_json(url, params, ttl_hours=None if finished_day else 1).get("events", [])


def _parse_odds(odds, teams):
    out = {"home_spread": np.nan, "total_line": np.nan, "home_ml": np.nan, "away_ml": np.nan}
    if not odds:
        return out
    o = odds[0] or {}
    out["total_line"] = _num(o.get("overUnder"))
    out["home_ml"] = _num((o.get("homeTeamOdds") or {}).get("moneyLine"))
    out["away_ml"] = _num((o.get("awayTeamOdds") or {}).get("moneyLine"))
    details = str(o.get("details") or "").strip()
    if details.upper().startswith("EVEN") or details.upper() == "PK":
        out["home_spread"] = 0.0
    elif " " in details:
        abbr, val = details.rsplit(" ", 1)
        val = _num(val)
        if not np.isnan(val):
            if abbr.strip().upper() == teams["home"]["abbr"].upper():
                out["home_spread"] = val
            elif abbr.strip().upper() == teams["away"]["abbr"].upper():
                out["home_spread"] = -val
    if np.isnan(out["home_spread"]):
        out["home_spread"] = _num(o.get("spread"))  # ESPN lists this from the home side
    return out


def _parse_event(ev):
    comp = (ev.get("competitions") or [{}])[0]
    teams = {}
    for c in comp.get("competitors", []):
        t = c.get("team", {}) or {}
        recs = {(r.get("type") or r.get("name") or "").lower(): r.get("summary")
                for r in (c.get("records") or []) if isinstance(r, dict)}
        teams[c.get("homeAway")] = {
            "id": str(t.get("id")), "abbr": t.get("abbreviation", "") or "",
            "name": t.get("displayName", "") or "", "short": t.get("shortDisplayName", "") or "",
            "location": t.get("location", "") or "", "score": _num(c.get("score")),
            "record": recs.get("total") or recs.get("overall") or "",
            "home_record": recs.get("home") or "", "road_record": recs.get("road") or recs.get("away") or "",
        }
    if "home" not in teams or "away" not in teams:
        return None
    status = (comp.get("status") or ev.get("status") or {}).get("type", {}) or {}
    venue = comp.get("venue", {}) or {}
    addr = venue.get("address", {}) or {}
    g = {"id": str(ev.get("id")),
         "date": pd.to_datetime(ev.get("date"), utc=True).tz_convert(None),
         "home": teams["home"], "away": teams["away"],
         "completed": bool(status.get("completed")),
         "neutral": bool(comp.get("neutralSite")), "indoor": bool(venue.get("indoor")),
         "city": addr.get("city"), "state": addr.get("state"), "venue": venue.get("fullName"),
         "venue_id": str(venue.get("id") or "")}
    g.update(_parse_odds(comp.get("odds") or [], teams))
    return g


def _team_matches(t, query, strict=True):
    q = str(query or "").strip()
    if not q:
        return False
    canon = TO_ESPN.get(q.upper(), q.upper())
    if canon == t["abbr"].upper():
        return True
    ql = q.lower()
    names = [t["name"].lower(), t["short"].lower(), t["location"].lower()]
    if ql in names:
        return True
    if strict:
        return False
    return len(ql) > 3 and any(n.startswith(ql) or ql in n for n in names if n)


def find_game(sport, date, team, opponent=None):
    """Find a team's game on a date. Returns (game, 'home'/'away') or (None, None)."""
    events = [g for g in (_parse_event(e) for e in espn_scoreboard(sport, date)) if g]
    for strict in (True, False):
        for g in events:
            for side, other in (("home", "away"), ("away", "home")):
                if _team_matches(g[side], team, strict) and (
                        opponent is None or _team_matches(g[other], opponent, strict)):
                    return g, side
    return None, None


def espn_injuries(sport):
    url = f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_PATH[sport]}/injuries"
    try:
        data = _get_json(url, ttl_hours=1)
    except RuntimeError:
        data = {}           # ESPN down — the official report (below) can still fill in
    rows = []
    for team in data.get("injuries", []) or []:
        tname = team.get("displayName", "")
        for inj in team.get("injuries", []) or []:
            ath = inj.get("athlete", {}) or {}
            pos = ath.get("position") or {}
            det = inj.get("details") or {}
            body = " ".join(str(det.get(k, "")) for k in ("type", "location", "detail", "side")
                            if isinstance(det, dict)).strip()
            rows.append({"team": tname, "player": ath.get("displayName", ""),
                         "status": inj.get("status", ""),
                         "pos": pos.get("abbreviation", "") if isinstance(pos, dict) else str(pos),
                         "detail": inj.get("shortComment") or inj.get("longComment") or "",
                         "body": body, "date": str(inj.get("date") or "")[:10]})
    if sport in ("NBA", "NFL") and get_settings().get("official_injuries", True):
        rows = _merge_official(sport, rows)
    return pd.DataFrame(rows, columns=["team", "player", "status", "pos", "detail", "body", "date"])


# ----- error log: problems the app hits while working (shown in Settings → Health check,
# kept in errors.log so you can hand it to Claude for a fix)
_ERRORS = []


def log_error(where, err, level="error"):
    import traceback
    tb = "".join(traceback.format_exception(type(err), err, err.__traceback__))[-1500:] \
        if isinstance(err, BaseException) else str(err)
    entry = {"when": pd.Timestamp.now(tz="America/Chicago").strftime("%Y-%m-%d %H:%M"), "where": where,
             "error": f"{type(err).__name__}: {err}"[:300] if isinstance(err, BaseException) else str(err)[:300],
             "trace": tb, "level": level}
    _ERRORS.append(entry)
    del _ERRORS[:-200]
    try:
        with open(os.path.join(data_dir(), "errors.log"), "a", encoding="utf-8") as f:
            f.write(f"[{entry['when']}] {where}: {entry['error']}\n")
    except Exception:  # noqa: BLE001
        pass


# ----- official injury reports (faster than ESPN's page): the NBA's own report, posted
# every 15 minutes on game days, and the NFL's practice/game-status reports (nflverse).
NBA_TEAM_NAMES = [
    "Atlanta Hawks", "Boston Celtics", "Brooklyn Nets", "Charlotte Hornets", "Chicago Bulls",
    "Cleveland Cavaliers", "Dallas Mavericks", "Denver Nuggets", "Detroit Pistons", "Golden State Warriors",
    "Houston Rockets", "Indiana Pacers", "LA Clippers", "Los Angeles Clippers", "Los Angeles Lakers",
    "Memphis Grizzlies", "Miami Heat", "Milwaukee Bucks", "Minnesota Timberwolves", "New Orleans Pelicans",
    "New York Knicks", "Oklahoma City Thunder", "Orlando Magic", "Philadelphia 76ers", "Phoenix Suns",
    "Portland Trail Blazers", "Sacramento Kings", "San Antonio Spurs", "Toronto Raptors", "Utah Jazz",
    "Washington Wizards"]
_OFFICIAL = {"nba": (0.0, None, ""), "nfl": (0.0, None, "")}
_STATUS_RE = None


def _ensure_pypdf():
    try:
        import pypdf  # noqa: F401
        return True
    except ImportError:
        import subprocess
        import sys
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pypdf"], check=True, timeout=180)
            import pypdf  # noqa: F401,F811
            return True
        except Exception:  # noqa: BLE001
            return False


def _latest_nba_report_url():
    """The newest official NBA injury report PDF (they're named by date and time, Eastern)."""
    import requests
    now = pd.Timestamp.now(tz="America/New_York").tz_localize(None)
    base = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_"
    t = now.floor("15min")
    for _ in range(64):                       # up to 16 hours back
        names = [f"{t:%Y-%m-%d}_{t:%I}_{t:%M}{t:%p}"]
        if t.minute == 0:
            names.append(f"{t:%Y-%m-%d}_{t:%I}{t:%p}")   # older hourly style
        for nm in names:
            url = base + nm + ".pdf"
            try:
                r = requests.head(url, timeout=4, allow_redirects=True)
                if r.status_code == 200:
                    return url, t
            except Exception:  # noqa: BLE001
                return None, None        # the site isn't answering at all — don't keep trying
        t -= pd.Timedelta(minutes=15)
    return None, None


def parse_nba_injury_text(text):
    """Rows from the report's text: team, player (First Last), status, reason."""
    import re
    global _STATUS_RE
    if _STATUS_RE is None:
        _STATUS_RE = re.compile(r"^(?P<pre>.*?)(?P<last>[A-Z][A-Za-z'\.\- ]*?(?: Jr\.| Sr\.| II| III| IV)?), "
                                r"(?P<first>[A-Z][A-Za-z'\.\-]+(?: [A-Z][A-Za-z'\.\-]+)?) "
                                r"(?P<status>Out|Doubtful|Questionable|Probable|Available)\b(?P<reason>.*)$")
    rows, team = [], ""
    for line in str(text).splitlines():
        line = " ".join(line.split())
        for tn in NBA_TEAM_NAMES:
            if tn in line:
                team = "LA Clippers" if tn == "Los Angeles Clippers" else tn
                line_after = line.split(tn, 1)[1].strip()
                break
        else:
            line_after = line
        m = _STATUS_RE.match(line_after)
        if not m or not team:
            continue
        last = m.group("last").strip()
        last = re.sub(r"^(\d{2}/\d{2}/\d{4}\s+)?(\d{1,2}:\d{2}\s*\(ET\)\s+)?([A-Z]{2,3}@[A-Z]{2,3}\s+)?", "", last)
        rows.append({"team": team, "player": f"{m.group('first').strip()} {last}".strip(),
                     "status": m.group("status"), "reason": m.group("reason").strip(" -")[:80]})
    return pd.DataFrame(rows, columns=["team", "player", "status", "reason"])


_FETCHING = {}
_FETCH_LOCK = threading.Lock()


def _claim(key):
    """True if this thread should fetch `key`; False if another thread already is."""
    with _FETCH_LOCK:
        if _FETCHING.get(key):
            return False
        _FETCHING[key] = True
        return True


def _release(key):
    with _FETCH_LOCK:
        _FETCHING.pop(key, None)


def nba_official_injuries():
    """Newest official NBA injury report as a table (cached 15 min). Empty if unreachable."""
    t0, df, _ = _OFFICIAL["nba"]
    if df is not None and time.time() - t0 < 900:
        return df
    if not _claim("nba_inj"):
        return df if df is not None else pd.DataFrame(columns=["team", "player", "status", "reason"])
    try:
        return _nba_official_injuries()
    finally:
        _release("nba_inj")


def _nba_official_injuries():
    out = pd.DataFrame(columns=["team", "player", "status", "reason"])
    when = ""
    try:
        url, ts = _latest_nba_report_url()
        if url and _ensure_pypdf():
            import io as _io
            import requests
            from pypdf import PdfReader
            with _HTTP_SLOTS:
                r = requests.get(url, timeout=30)
            r.raise_for_status()
            text = "\n".join(pg.extract_text() or "" for pg in PdfReader(_io.BytesIO(r.content)).pages)
            out = parse_nba_injury_text(text)
            when = ts.strftime("%-I:%M %p ET")
    except Exception as err:  # noqa: BLE001
        log_error("official NBA injury report", err, level="warn")
    _OFFICIAL["nba"] = (time.time(), out, when)
    return out


def nfl_official_injuries():
    """This week's NFL game-status + practice reports (nflverse)."""
    t0, df, _ = _OFFICIAL["nfl"]
    if df is not None and time.time() - t0 < 3600:
        return df
    out = pd.DataFrame(columns=["team", "player", "status", "reason", "practice"])
    try:
        import nflreadpy as nfl
        season = _season_start()
        raw = _retry(lambda: nfl.load_injuries([season]))
        raw = raw.to_pandas() if hasattr(raw, "to_pandas") else raw
        if len(raw):
            wk = raw[raw["week"] == raw["week"].max()]
            out = pd.DataFrame({"team": wk["team"].astype(str), "player": wk["full_name"].astype(str),
                                "status": wk["report_status"].fillna("").astype(str),
                                "reason": wk["report_primary_injury"].fillna(wk["practice_primary_injury"]).fillna("").astype(str),
                                "practice": wk["practice_status"].fillna("").astype(str)})
    except Exception as err:  # noqa: BLE001
        log_error("NFL injury/practice report", err, level="warn")
    _OFFICIAL["nfl"] = (time.time(), out, "this week")
    return out


def _merge_official(sport, rows):
    """Let the official report overrule ESPN's page (it's newer and it's the league's own)."""
    try:
        off = nba_official_injuries() if sport == "NBA" else nfl_official_injuries() if sport == "NFL" else None
    except Exception:  # noqa: BLE001
        off = None
    if off is None or off.empty:
        return rows
    today = str(_day().date())
    idx = {_norm_name(r["player"]): i for i, r in enumerate(rows)}
    team_full = {}
    if sport == "NFL":
        try:
            for t in espn_teams("NFL"):
                team_full[ESPN_TO_NFLV.get(t["abbr"], t["abbr"])] = t["name"]
                team_full[t["abbr"]] = t["name"]
        except Exception:  # noqa: BLE001
            pass
    for o in off.itertuples(index=False):
        status = str(o.status or "").strip()
        practice = str(getattr(o, "practice", "") or "")
        if not status and "did not participate" in practice.lower() and "rest" not in str(o.reason).lower():
            status = "Questionable"           # missed practice (not a rest day), no game status yet
        if not status:
            continue
        stamp = _OFFICIAL["nba" if sport == "NBA" else "nfl"][2]
        detail = f"Official report ({stamp}): {status}" + (f" — {o.reason}" if o.reason else "") \
            + (f" · practice: {practice}" if practice else "")
        key = _norm_name(o.player)
        if key in idx:
            r = rows[idx[key]]
            r.update(status=status, detail=detail, date=today)
        else:
            team = team_full.get(str(o.team), str(o.team)) if sport == "NFL" else o.team
            rows.append({"team": team, "player": o.player, "status": status, "pos": "", "detail": detail,
                         "body": str(o.reason or ""), "date": today})
    return rows




_REPLAY = threading.local()   # set while replaying a past game: nothing from "today" may leak in


def _replaying():
    return bool(getattr(_REPLAY, "on", False))


# ----- daily snapshots: what the app KNEW on a day (injury report, kickoff forecast, sportsbook odds),
# saved as it goes so a later replay of that day can use exactly that — never today's news.
_SNAP_LOCK = threading.Lock()
_SNAP_MEM = {}


def _snap_path(date, name):
    return os.path.join(data_dir(), "snapshots", str(_day(date).date()), name + ".json")


def snap_load(date, name):
    if date is None:
        return {}
    k = (str(_day(date).date()), name)
    with _SNAP_LOCK:
        if k in _SNAP_MEM:
            return _SNAP_MEM[k]
    try:
        with open(_snap_path(date, name)) as f:
            d = json.load(f)
    except Exception:  # noqa: BLE001
        d = {}
    with _SNAP_LOCK:
        _SNAP_MEM[k] = d
    return d


def snap_save(date, name, upd):
    """Merge `upd` into that day's snapshot file (written only when something changed)."""
    if not upd or _replaying():
        return
    try:
        cur = dict(snap_load(date, name))
        if all(cur.get(k) == v for k, v in upd.items()):
            return
        cur.update(upd)
        path = _snap_path(date, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with _SNAP_LOCK:
            with open(path + ".tmp", "w") as f:
                json.dump(cur, f, default=str)
            os.replace(path + ".tmp", path)
            _SNAP_MEM[(str(_day(date).date()), name)] = cur
        _mark_dirty()
    except Exception as err:  # noqa: BLE001
        log_error("snapshot", err, level="warn")


def snapshot_injuries(sports, date=None):
    """Save today's injury report for each sport (called by every scan and pre-game check)."""
    for sp in sports:
        try:
            inj = espn_injuries(sp)
        except Exception:  # noqa: BLE001
            continue
        if inj is not None and len(inj):
            snap_save(date, f"injuries_{sp}", {"rows": inj.astype(str).to_dict("records")})


def _team_injuries(sport, team_info):
    if _replaying():      # the report as it was THAT day (saved then), never today's
        rows = snap_load(getattr(_REPLAY, "date", None), f"injuries_{sport}").get("rows") or []
        inj = pd.DataFrame(rows, columns=["player", "status", "detail", "body", "date", "pos", "team"]) if rows else \
            pd.DataFrame(columns=["player", "status", "detail", "body", "date", "pos", "team"])
        if inj.empty or team_info is None:
            return inj.iloc[0:0]
        names = {team_info["name"].lower(), team_info["location"].lower(), team_info["short"].lower()}
        return inj[inj["team"].astype(str).str.lower().isin(names)]
    inj = espn_injuries(sport)
    if inj.empty or team_info is None:
        return inj.iloc[0:0]
    names = {team_info["name"].lower(), team_info["location"].lower(), team_info["short"].lower()}
    return inj[inj["team"].str.lower().isin(names)]


# ============================================================ RESULTS =====

_RESULT_COLS = ["id", "date", "season", "neutral", "home_id", "away_id", "home_name",
                "away_name", "home_loc", "away_loc", "home_abbr", "away_abbr", "home_pts", "away_pts",
                "home_spread", "total_line"]


_PROGRESS = {"fn": None, "lo": 0.0, "hi": 1.0}


def _report(frac, desc):
    """Send progress to the app's progress bar, if one is listening."""
    fn = _PROGRESS["fn"]
    if fn:
        try:
            fn(_PROGRESS["lo"] + (_PROGRESS["hi"] - _PROGRESS["lo"]) * max(0.0, min(1.0, frac)), desc)
        except Exception:  # noqa: BLE001
            pass


def _game_days(sport, days):
    """Skip days that never have games (football), to download less."""
    if sport not in OUTDOOR_SPORTS:
        return list(days)
    keep = {"NFL": {0, 3, 4, 5, 6}, "CFB": {1, 2, 3, 4, 5}}[sport]   # Mon=0 … Sun=6
    out = []
    for d in days:
        m_, dd = d.month, d.day
        if d.weekday() in keep or (m_ == 12 and dd >= 15) or m_ == 1 or (m_ in (8, 9) and dd <= 8):
            out.append(d)
    return out


def season_results(sport, as_of=None, include_last=True, verbose=True, full_last=False):
    """Every completed game this season (and the useful part of last season), from ESPN, cached.
    Basketball: once the new season is a month old, last season barely counts (recent games
    weigh far more), so it isn't downloaded at all — that used to be ~250 extra days."""
    as_of = _day(as_of)
    start = _season_start(as_of)
    om, od = SEASON_OPEN[sport]
    cm, cd = SEASON_CLOSE[sport]
    cur_open = pd.Timestamp(start, om, od)
    plan = []
    if include_last:
        p_open, p_close = pd.Timestamp(start - 1, om, od), pd.Timestamp(start, cm, cd)
        if sport in ("NBA", "CBB") and not full_last:
            days_in = (as_of - cur_open).days
            if days_in < 30:                                   # early season: borrow last season's finish
                plan.append((start - 1, pd.date_range(p_close - pd.Timedelta(days=60), p_close)))
        else:
            plan.append((start - 1, pd.date_range(p_open, p_close)))
    end = min(pd.Timestamp(start + 1, cm, cd), as_of - pd.Timedelta(days=1))
    plan.append((start, pd.date_range(cur_open, end) if end >= cur_open else []))
    plan = [(season, _game_days(sport, days)) for season, days in plan]
    key = ("results", sport, as_of, tuple(season for season, _ in plan))
    if key in _cache:
        return _cache[key]
    games = {}
    total = sum(len(d) for _, d in plan) or 1
    done = 0
    for season, days in plan:
        if verbose and len(days):
            print(f"Loading {sport} {season}-{str(season + 1)[-2:]} results "
                  f"({len(days)} days — slow the first time, cached after)...")
        for k in range(0, len(days), 25):
            chunk = days[k:k + 25]
            for events in _parallel(lambda d: espn_scoreboard(sport, d), chunk):
                if isinstance(events, Exception):
                    continue
                for ev in events:
                    g = _parse_event(ev)
                    if g and g["completed"] and not (np.isnan(g["home"]["score"]) or np.isnan(g["away"]["score"])):
                        g["season"] = season
                        games[g["id"]] = g
            done += len(chunk)
            _report(done / total, f"Downloading {sport} scores — {done} of {total} days")
    rows = [{"id": g["id"], "date": g["date"], "season": g["season"], "neutral": g["neutral"],
             "home_id": g["home"]["id"], "away_id": g["away"]["id"],
             "home_name": g["home"]["name"], "away_name": g["away"]["name"],
             "home_abbr": g["home"]["abbr"], "away_abbr": g["away"]["abbr"],
             "home_loc": g["home"]["location"], "away_loc": g["away"]["location"],
             "home_pts": g["home"]["score"], "away_pts": g["away"]["score"],
             "home_spread": g["home_spread"], "total_line": g["total_line"]} for g in games.values()]
    df = pd.DataFrame(rows, columns=_RESULT_COLS).sort_values("date").reset_index(drop=True)
    df = _add_rest(df)
    _cache[key] = df
    return df


def _add_rest(df):
    if df.empty:
        df["home_rest"], df["away_rest"] = [], []
        return df
    long = pd.concat([
        df[["id", "date", "home_id"]].rename(columns={"home_id": "team"}),
        df[["id", "date", "away_id"]].rename(columns={"away_id": "team"})]).sort_values("date")
    long["rest"] = (long.groupby("team")["date"].diff().dt.total_seconds() / 86400).round()
    long["rest"] = long["rest"].fillna(7).clip(0, 14)
    lookup = long.set_index(["id", "team"])["rest"].to_dict()
    df["home_rest"] = [lookup.get((i, t), 7) for i, t in zip(df["id"], df["home_id"])]
    df["away_rest"] = [lookup.get((i, t), 7) for i, t in zip(df["id"], df["away_id"])]
    return df


def _days_since(results, team_id, when):
    past = results[((results["home_id"] == team_id) | (results["away_id"] == team_id))
                   & (results["date"] < when)]
    if past.empty:
        return 7.0
    return float(np.clip(round((when - past["date"].iloc[-1]).total_seconds() / 86400), 0, 14))


def _team_avg_points(results, team_id, season):
    r = results[results["season"] == season]
    pts = pd.concat([r.loc[r["home_id"] == team_id, "home_pts"], r.loc[r["away_id"] == team_id, "away_pts"]])
    return float(pts.mean()) if len(pts) >= 3 else np.nan


def _team_avg_allowed(results, season):
    """team id -> points allowed per game in a season, plus name lookups."""
    r = results[results["season"] == season]
    allowed = pd.concat([
        r[["home_id", "away_pts"]].set_axis(["team", "allowed"], axis=1),
        r[["away_id", "home_pts"]].set_axis(["team", "allowed"], axis=1)])
    by_id = allowed.groupby("team")["allowed"].mean().to_dict()
    names = {}
    for side in ("home", "away"):
        for tid, nm, loc in zip(r[f"{side}_id"], r[f"{side}_name"], r[f"{side}_loc"]):
            names.setdefault(str(nm).lower(), tid)
            names.setdefault(str(loc).lower(), tid)
    return by_id, names


def _lookup_team_id(names, query):
    q = str(query).lower().strip()
    if q in names:
        return names[q]
    hits = [tid for nm, tid in names.items() if nm.startswith(q) or q.startswith(nm + " ")]
    return hits[0] if hits else None


# ======================================================== WEATHER =====

def football_weather(game):
    """Forecast at kickoff for an outdoor game (Open-Meteo, free, ~16 days ahead)."""
    if game is None or game.get("indoor") or not game.get("city"):
        return None
    kick = game["date"]
    if _replaying():      # the kickoff forecast as saved that day (None if the app didn't look)
        return snap_load(kick, "weather").get(str(game.get("id"))) or None
    days_ahead = (kick.normalize() - _day()).days
    if days_ahead > 15 or days_ahead < -1:
        return None
    try:
        geo = _get_json("https://geocoding-api.open-meteo.com/v1/search",
                        {"name": game["city"], "count": 10, "countryCode": "US"}, ttl_hours=None)
        results = geo.get("results") or []
        if not results:
            return None
        st = str(game.get("state") or "").lower()
        place = next((x for x in results if st and (str(x.get("admin1", "")).lower() == st
                      or str(x.get("admin1_code", "")).lower() == st)), results[0])
        fc = _get_json("https://api.open-meteo.com/v1/forecast", {
            "latitude": place["latitude"], "longitude": place["longitude"],
            "hourly": "temperature_2m,precipitation,precipitation_probability,wind_speed_10m,wind_gusts_10m,snowfall",
            "temperature_unit": "fahrenheit", "wind_speed_unit": "mph", "precipitation_unit": "inch",
            "timezone": "UTC", "start_date": kick.strftime("%Y-%m-%d"),
            "end_date": (kick + pd.Timedelta(days=1)).strftime("%Y-%m-%d")}, ttl_hours=2)
        h = pd.DataFrame(fc["hourly"])
        h["time"] = pd.to_datetime(h["time"])
        window = h[(h["time"] >= kick.floor("h")) & (h["time"] <= kick + pd.Timedelta(hours=3))]
        if window.empty:
            return None
        out_w = {"temp": float(window["temperature_2m"].mean()),
                "wind": float(window["wind_speed_10m"].mean()),
                "gust": float(window["wind_gusts_10m"].max()),
                "precip": float(window["precipitation"].sum()),
                "precip_prob": float(window["precipitation_probability"].max()),
                "snow": float(window["snowfall"].sum()) if "snowfall" in window else 0.0,
                "place": f"{game['city']}, {game.get('state') or ''}".strip(", ")}
        if days_ahead <= 1:
            snap_save(kick, "weather", {str(game.get("id")): out_w})
        return out_w
    except (RuntimeError, KeyError, TypeError, ValueError):
        return None


# NFL game totals vs wind, measured on 2010-25 (~4,300 games, kickoff wind from nflverse): every mph above
# 4 takes ~0.3 points off the total, and domes / calm days score ~1 point MORE than a weather-blind team
# rating (the ratings average over all weather). Judged on 2020-25 it beat the old steps (blended miss²
# 173.3 vs 174.2; over/under side right 53.0% vs 52.6%; a version fit only on 2010-19 also beat them,
# 173.6 — the slope used leans toward recent seasons, where wind mattered more). The closing total only
# moves ~a third as much, so windy games have gone under it. Props keep the old steps: a per-mph version
# tested on 2023-25 player games was no better. College football keeps the old steps (no data to test).
WX_TOTAL_PER_MPH = -0.30
WX_CALM_MPH = 4.0
WX_AVG_EXCESS = 3.2         # average mph above 4 over all NFL games (domes count 0) → average game unchanged


def weather_factors(w, sport=None, indoor=False):
    """Props: rules of thumb (tested on 2023-25 NFL games, as good as a per-mph rule). NFL game totals:
    measured per mph of wind (WX_TOTAL_PER_MPH), balanced so the average game is unchanged."""
    f = {"pass": 1.0, "rush": 1.0, "qb": 1.0, "total_pts": 0.0, "notes": [], "bad": False}
    nfl = sport == "NFL"
    if nfl and indoor:
        f["total_pts"] = WX_TOTAL_PER_MPH * (0.0 - WX_AVG_EXCESS)
        return f
    if not w:
        return f
    if nfl:
        f["total_pts"] += WX_TOTAL_PER_MPH * (max(w["wind"] - WX_CALM_MPH, 0.0) - WX_AVG_EXCESS)
    # 2026-12-06: measured on NFL player games 2012-22 against each player's own recent average (after the
    # Vegas total and spread), checked on 2023-25 bad-weather games. Before this, bad weather cut passing but
    # gave the RUN game nothing, so RBs in cold/windy games beat their projections by ~9%. Now: RBs get more,
    # QBs get cut harder in real wind (they threw ~15% under even the old cut). "qb" = the QB's own passing.
    # Everything scales with HOW bad it is (no on/off switches): a sprinkle barely moves anything,
    # a downpour or real snow moves a lot, and nothing goes past the measured worst case.
    wind = float(w["wind"])
    wpts = [0, 8, 10, 15, 20, 30]                             # mph
    f["pass"] *= float(np.interp(wind, wpts, [1, 1, 0.97, 0.92, 0.86, 0.80]))   # measured to 20 mph
    f["qb"] *= float(np.interp(wind, wpts, [1, 1, 1, 0.95, 0.90, 0.87]))
    f["rush"] *= float(np.interp(wind, wpts, [1, 1, 1, 1.02, 1.06, 1.08]))
    if not nfl:
        f["total_pts"] -= float(np.interp(wind, [0, 8, 10, 15, 20, 30], [0, 0, 1.0, 2.5, 4.0, 5.5]))
    if wind >= 10:
        f["notes"].append(f"{'very windy' if wind >= 20 else 'windy' if wind >= 15 else 'breezy'} {wind:.0f} mph")
    # rain / snow — MEASURED on NFL player games 2012-25 using the real kickoff conditions in the official
    # gamebooks (nflverse play-by-play 'weather'; 177 rain games, 35 snow games), against each player's own
    # recent average, on top of Vegas, spread, wind and cold. Snow: RB rushing +24% (±8), carries +7%,
    # receivers −9% yards / −5% catches, QB passing −6%. Rain: receivers −6.5% yards (±2.6), RB +2%, QB passing
    # about flat. Matches published work (nflfastR: snow ≈ +45 team rush yards a game; rain hurts passing,
    # rushing barely up). Scaled by how much is forecast, so a flurry or a sprinkle moves things a little and a
    # real storm moves them a lot; each effect stops at 1.3× the measured average.
    snow = float(w.get("snow") or 0)
    sev_s = min(1.3, 0.4 + snow) if snow >= 0.1 else 0.0
    sev_r = 0.0 if sev_s else min(1.3, float(w["precip"]) / 0.3)
    if not sev_s and w["precip_prob"] >= 70:
        sev_r = max(sev_r, 0.2)
    sev = max(sev_s, sev_r)
    if sev_s:
        f["rush"] *= 1 + 0.18 * sev_s
        f["pass"] *= 1 - 0.08 * sev_s
        f["qb"] *= 1 + 0.02 * sev_s            # QBs lose a bit less than receivers (−6% vs −9%)
        f["total_pts"] -= 2.5 * sev_s
        f["notes"].append(f"{'heavy ' if snow >= 1 else ''}snow ({snow:.1f} in forecast)")
    elif sev_r >= 0.05:
        f["rush"] *= 1 + 0.03 * sev_r
        f["pass"] *= 1 - 0.065 * sev_r
        f["qb"] *= 1 + 0.04 * sev_r            # QB passing yards held about flat in rain
        f["total_pts"] -= 3.0 * sev_r
        f["notes"].append(f"{'heavy ' if sev_r >= 1 else 'steady ' if sev_r >= 0.5 else 'light '}rain "
                          f"({w['precip']:.2f} in, {w['precip_prob']:.0f}% chance)")
    temp = float(w["temp"])
    f["pass"] *= float(np.interp(temp, [15, 25, 35, 40], [0.95, 0.96, 0.97, 1.0]))
    f["rush"] *= float(np.interp(temp, [15, 25, 35, 40], [1.09, 1.08, 1.03, 1.0]))
    if temp <= 25:
        f["total_pts"] -= 1.5
    if temp <= 35:
        f["notes"].append(f"{'cold' if temp <= 25 else 'chilly'} {temp:.0f}°F")
    f["bad"] = wind >= 15 or temp <= 35 or sev >= 0.15
    return f


# ======================================================= TEAM RATINGS =====

def _rest_flags(sport, rest):
    if sport in ("NBA", "CBB"):
        return [float(rest <= 1), 0.0]                 # back-to-back
    return [float(rest <= 5), float(rest >= 12)]       # short week, off a bye


def fit_ratings(sport, results, as_of):
    """Offense/defense rating per team + home edge + rest effects (weighted ridge)."""
    past = results[results["date"] < as_of]
    if len(past) < 20:
        raise ValueError("Not enough finished games yet to rate teams.")
    teams = pd.unique(pd.concat([past["home_id"], past["away_id"]]))
    idx = {t: i for i, t in enumerate(teams)}
    n = len(teams)
    cur_season = _season_start(as_of)
    ri, cj, extra, y, w = [], [], [], [], []
    for r in past.itertuples(index=False):
        wt = 0.5 ** ((as_of - r.date).days / HALF_LIFE_DAYS[sport])
        if r.season < cur_season:
            wt *= 0.6
        for team, opp, pts, sign, rt, ro in (
                (r.home_id, r.away_id, r.home_pts, 1, r.home_rest, r.away_rest),
                (r.away_id, r.home_id, r.away_pts, -1, r.away_rest, r.home_rest)):
            k = len(y)
            ri += [k, k]
            cj += [idx[team], n + idx[opp]]
            extra.append([0 if r.neutral else sign] + _rest_flags(sport, rt) + _rest_flags(sport, ro))
            y.append(pts)
            w.append(wt)
    X = sparse.hstack([sparse.csr_matrix((np.ones(len(ri)), (ri, cj)), shape=(len(y), 2 * n)),
                       sparse.csr_matrix(np.array(extra, dtype=float))]).tocsr()
    model = Ridge(alpha=RIDGE_ALPHA[sport]).fit(X, np.array(y), sample_weight=np.array(w))
    c = model.coef_
    # Team-specific home/road edge: how much better (or worse) than its rating a team
    # plays at home and on the road. Shrunk hard toward 0 because samples are small.
    res = np.array(y) - model.predict(X)
    split = {"home": {}, "away": {}}
    acc = {}
    for i, r in enumerate(past.itertuples(index=False)):
        if r.neutral:
            continue
        m_res = res[2 * i] - res[2 * i + 1]          # home team's margin vs expectation
        for team, side, val in ((r.home_id, "home", m_res), (r.away_id, "away", -m_res)):
            a = acc.setdefault((team, side), [0.0, 0.0])
            a[0] += w[2 * i] * val
            a[1] += w[2 * i]
    cap = SPLIT_CAP[sport]
    for (team, side), (sv, sw) in acc.items():
        if sw > 0:
            split[side][team] = float(np.clip(sv / sw * sw / (sw + 15), -cap, cap))
    return {"sport": sport, "mu": float(model.intercept_),
            "off": dict(zip(teams, c[:n])), "def": dict(zip(teams, c[n:2 * n])),
            "home": float(c[2 * n]), "rest": c[2 * n + 1:2 * n + 5], "split": split}


def predict_score(R, home_id, away_id, neutral, home_rest, away_rest):
    hs = 0 if neutral else 1
    rh, ra = _rest_flags(R["sport"], home_rest), _rest_flags(R["sport"], away_rest)
    ph = R["mu"] + R["off"].get(home_id, 0) + R["def"].get(away_id, 0) + R["home"] * hs \
        + float(np.dot(R["rest"], rh + ra))
    pa = R["mu"] + R["off"].get(away_id, 0) + R["def"].get(home_id, 0) - R["home"] * hs \
        + float(np.dot(R["rest"], ra + rh))
    if not neutral and "split" in R:   # this team's own home / road tendency
        edge = R["split"]["home"].get(home_id, 0.0) + R["split"]["away"].get(away_id, 0.0)
        ph += edge / 2
        pa -= edge / 2
    return ph, pa


_NFL_M = np.arange(-70, 71)
_NFL_LOGW = np.log(np.array([NFL_KEY_W[min(abs(int(m_)), len(NFL_KEY_W) - 1)] for m_ in _NFL_M]))


def _nfl_pmf_at(loc):
    lp = -0.5 * ((_NFL_M - float(loc)) / NFL_KEY_SD) ** 2 + _NFL_LOGW
    p = np.exp(lp - lp.max())
    return p / p.sum()


_NFL_PMF_CACHE = {}


def _nfl_margin_pmf(fair):
    """Chance of each final NFL margin (home − away) when the fair margin is `fair`: the bell curve
    reshaped by how often each margin really happens (3 and 7 far more than 2 or 9 — NFL_KEY_W), and
    centered so a line AT the fair margin is a coin flip (ties split), like the market's own number."""
    key = round(float(fair), 3)
    hit = _NFL_PMF_CACHE.get(key)
    if hit is not None:
        return hit
    # median of the margin with each whole-number score spread evenly over its point (k ± 0.5) = fair:
    # at a whole number that's 'ties split', and in between it moves smoothly (7.25 ≠ 7.75)
    k = math.floor(key + 0.5)
    lo, hi = key - 15.0, key + 15.0
    for _ in range(40):
        mid = (lo + hi) / 2
        p = _nfl_pmf_at(mid)
        if p[_NFL_M >= k + 1].sum() + p[_NFL_M == k].sum() * (k + 0.5 - key) > 0.5:
            hi = mid
        else:
            lo = mid
    p = _nfl_pmf_at((lo + hi) / 2)
    if len(_NFL_PMF_CACHE) > 20000:
        _NFL_PMF_CACHE.clear()
    _NFL_PMF_CACHE[key] = p
    return p


def p_cover(sport, margin, home_spread):
    """Chance the home side covers `home_spread` (betting notation, home −3 → −3) when the expected
    home margin is `margin`. Pushes are left out (a pushed bet just returns the stake). NFL uses the
    real margin shape (key numbers); other sports the bell curve."""
    if home_spread is None or np.isnan(home_spread) or np.isnan(margin):
        return np.nan
    if sport == "NFL":
        p = _nfl_margin_pmf(margin)
        v = _NFL_M + home_spread
        win, push = float(p[v > 0].sum()), float(p[v == 0].sum())
        return win / max(1 - push, 1e-9)
    return float(norm.cdf((margin + home_spread) / MARGIN_SD[sport]))


def p_push(sport, margin, home_spread):
    """Chance the spread pushes (whole-number NFL lines only; 0 elsewhere)."""
    if sport != "NFL" or home_spread is None or np.isnan(home_spread) or float(home_spread) % 1:
        return 0.0
    p = _nfl_margin_pmf(margin)
    return float(p[(_NFL_M + home_spread) == 0].sum())


def p_win(sport, margin):
    """Chance the home side wins outright (ties left out) for an expected home margin."""
    if np.isnan(margin):
        return np.nan
    if sport == "NFL":
        p = _nfl_margin_pmf(margin)
        w_, t_ = float(p[_NFL_M > 0].sum()), float(p[_NFL_M == 0].sum())
        return w_ / max(1 - t_, 1e-9)
    return float(norm.cdf(margin / MARGIN_SD[sport]))


def _game_probs(sport, g, ph, pa):
    """Win / cover / over chances. The model's numbers are blended with the market
    (TEAM_MARKET_WEIGHT) — betting lines are sharp, so a model that disagrees a lot
    is usually partly wrong. Edges shrink but get more honest."""
    margin, total = ph - pa, ph + pa
    w = TEAM_MARKET_WEIGHT
    adj = GAME_ADJ.get(sport) or {}
    mk_margin = -g["home_spread"] if not np.isnan(g["home_spread"]) else np.nan
    # how much of the model's disagreement with the line to keep (b) and any steady lean (a) —
    # learned from the season replay (see learn_from_backtest); default: keep half, no lean
    a_s, b_s = adj.get("spread", (0.0, 1 - w))
    a_t, b_t = adj.get("total", (0.0, 1 - w))
    b_margin = margin if np.isnan(mk_margin) else mk_margin + b_s * (margin - mk_margin) + a_s
    b_total = total if np.isnan(g["total_line"]) else g["total_line"] + b_t * (total - g["total_line"]) + a_t
    ph_ml, pa_ml = _american_to_prob(g["home_ml"]), _american_to_prob(g["away_ml"])
    mkt = ph_ml / (ph_ml + pa_ml) if not (np.isnan(ph_ml) or np.isnan(pa_ml)) else np.nan   # vig removed
    p_model = p_win(sport, margin)
    if adj and not np.isnan(mk_margin):     # the learned margin already carries the market's view
        pw_ = p_win(sport, b_margin)
        pw_ = pw_ if np.isnan(mkt) else 0.5 * pw_ + 0.5 * mkt
    else:
        pw_ = p_model if np.isnan(mkt) else (1 - w) * p_model + w * mkt
    out = {"home_pts": ph, "away_pts": pa, "margin": margin, "total": total,
           "margin_blend": b_margin, "total_blend": b_total,
           "p_home_win": _calibrate(pw_, "team", sport), "p_home_win_model": p_model, "mkt_home_win": mkt}
    out["p_home_cover"] = _calibrate(p_cover(sport, b_margin, g["home_spread"]), "team", sport) \
        if not np.isnan(g["home_spread"]) else np.nan
    out["p_push"] = p_push(sport, b_margin, g["home_spread"]) if not np.isnan(g["home_spread"]) else 0.0
    out["p_over"] = _calibrate(norm.cdf((b_total - g["total_line"]) / TOTAL_SD[sport]), "team", sport) \
        if not np.isnan(g["total_line"]) else np.nan
    return out


def _short(t):
    return t["abbr"] or t["short"] or t["name"]


# ----- outside college ratings (live game picks only — the season replay can't use them,
# since only TODAY's ratings are free and they already know how past games turned out)
#   CBB: Bart Torvik's T-Rank (free, close to KenPom): adjusted offense/defense/tempo
#   CFB: SP+ from collegefootballdata.com (your free key)
EXT_WEIGHT = {"CBB": 0.6, "CFB": 0.6}      # share of the margin/total that comes from the outside ratings
_EXT = {}
_TEAM_ALIASES = {"uconn": "connecticut", "nc state": "north carolina st", "ole miss": "mississippi",
                 "miami": "miami fl", "miami (oh)": "miami oh", "usc": "southern california",
                 "pitt": "pittsburgh", "lsu": "louisiana st", "smu": "southern methodist",
                 "tcu": "texas christian", "ucf": "central florida", "byu": "brigham young",
                 "unlv": "nevada las vegas", "vcu": "virginia commonwealth", "utep": "texas el paso",
                 "utsa": "texas san antonio", "uab": "alabama birmingham", "fiu": "florida international",
                 "st johns": "st johns", "saint marys": "saint marys", "app state": "appalachian st"}


def _team_key(n):
    import re
    n = _norm_name(n).replace("&", "and")
    n = re.sub(r"\bstate\b", "st", n)
    n = re.sub(r"\bsaint\b", "st", n) if n.startswith("saint ") and "marys" not in n else n
    return _TEAM_ALIASES.get(n, n)


def torvik_ratings(year=None):
    """{team key: (adj off, adj def, tempo)} from Bart Torvik. {} if unreachable."""
    year = year or (_season_start() + 1)
    k = ("torvik", year)
    if k in _EXT and time.time() - _EXT[k][0] < 6 * 3600:
        return _EXT[k][1]
    if not _claim(k):
        return _EXT.get(k, (0, {}))[1]
    try:
        return _torvik_fetch(year, k)
    finally:
        _release(k)


def _torvik_fetch(year, k):
    out = {}
    try:
        import io as _io
        import requests
        with _HTTP_SLOTS:
            r = requests.get(f"https://barttorvik.com/{year}_team_results.csv", timeout=30,
                             headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        df = pd.read_csv(_io.StringIO(r.text))
        cols = {c.lower().replace(" ", "").replace("_", ""): c for c in df.columns}
        ct = cols.get("team")
        co = cols.get("adjoe") or cols.get("adjo")
        cd = cols.get("adjde") or cols.get("adjd")
        cp = cols.get("adjt") or cols.get("adjtempo") or cols.get("tempo")
        if not (ct and co and cd and cp):
            raise ValueError(f"unexpected columns: {list(df.columns)[:12]}")
        for row in df[[ct, co, cd, cp]].itertuples(index=False):
            o, d, t = float(row[1]), float(row[2]), float(row[3])
            if 70 < o < 140 and 70 < d < 140 and 50 < t < 85:
                out[_team_key(row[0])] = (o, d, t)
        if len(out) < 100:
            raise ValueError(f"only {len(out)} teams read")
    except Exception as err:  # noqa: BLE001
        log_error("Bart Torvik ratings", err, level="warn")
        out = {}
    _EXT[k] = (time.time(), out)
    return out


def sp_plus(year=None):
    """{team key: SP+ rating} from collegefootballdata.com. {} without a key / if unreachable."""
    year = year or _season_start()
    k = ("sp", year)
    if k in _EXT and time.time() - _EXT[k][0] < 6 * 3600:
        return _EXT[k][1]
    out = {}
    try:
        if os.environ.get("CFBD_API_KEY"):
            data = _cfbd("/ratings/sp", year=year)
            for t in data or []:
                if t.get("team") and t.get("rating") is not None and str(t.get("team")).lower() != "nationalaverages":
                    out[_team_key(t["team"])] = float(t["rating"])
    except Exception as err:  # noqa: BLE001
        log_error("SP+ ratings", err, level="warn")
    _EXT[k] = (time.time(), out)
    return out


def _ext_lookup(table, team):
    for nm in (team.get("location"), team.get("name"), team.get("short")):
        if nm and _team_key(nm) in table:
            return table[_team_key(nm)]
    return None


def external_adjust(sport, g, ph, pa):
    """Blend the outside ratings into the predicted score. Returns (ph, pa, note or '')."""
    if sport not in EXT_WEIGHT or not get_settings().get("outside_ratings", True):
        return ph, pa, ""
    H, A, w = g["home"], g["away"], EXT_WEIGHT[sport]
    try:
        if sport == "CBB":
            tab = torvik_ratings()
            h, a = _ext_lookup(tab, H), _ext_lookup(tab, A)
            if not (h and a):
                return ph, pa, ""
            avg_o = float(np.mean([v[0] for v in tab.values()]))
            avg_t = float(np.mean([v[2] for v in tab.values()]))
            poss = h[2] * a[2] / avg_t
            hca = 0.0 if g["neutral"] else 0.014
            th = h[0] * a[1] / avg_o / 100 * poss * (1 + hca)
            ta = a[0] * h[1] / avg_o / 100 * poss * (1 - hca)
            m_new = (1 - w) * (ph - pa) + w * (th - ta)
            t_new = (1 - w) * (ph + pa) + w * (th + ta)
            note = f"T-Rank (Bart Torvik): {_short(H)} {th:.0f}–{ta:.0f} {_short(A)}"
        else:
            tab = sp_plus()
            h, a = _ext_lookup(tab, H), _ext_lookup(tab, A)
            if h is None or a is None:
                return ph, pa, ""
            m_ext = h - a + (0.0 if g["neutral"] else 2.5)
            m_new = (1 - w) * (ph - pa) + w * m_ext
            t_new = ph + pa
            note = f"SP+ ratings: {_short(H) if m_ext >= 0 else _short(A)} by {abs(m_ext):.1f}"
        return (t_new + m_new) / 2, (t_new - m_new) / 2, note
    except Exception as err:  # noqa: BLE001
        log_error(f"{sport} outside ratings", err)
        return ph, pa, ""


# ----- NBA referees: some crews call more fouls (more free throws, more points). Each ref's
# games this season (from box scores already saved) vs the closing total → a crew lean.
REF_SHRINK = 25            # a ref's games before his number is half-trusted
REF_TRUST = 0.5            # share of the crew lean added to the projected total
REF_CAP = 3.0              # never more than this many points either way
_REFS = {"t": 0.0, "tab": {}}


def _officials(summary):
    offs = ((summary or {}).get("gameInfo") or {}).get("officials") or []
    return [str(o.get("displayName") or o.get("fullName") or "").strip() for o in offs
            if (o.get("displayName") or o.get("fullName"))]


def ref_table():
    """{ref name: (lean in points vs the total, games)} from saved NBA games this season."""
    if time.time() - _REFS["t"] < 6 * 3600 and _REFS["tab"]:
        return _REFS["tab"]
    tab = {}
    try:
        res = season_results("NBA", _day(), include_last=False, verbose=False)
        res = res[res["season"] == _season_start()] if "season" in res.columns else res
        per = {}
        totals = []
        for r in res.itertuples(index=False):
            summ = _cached_json(f"{_espn_base('NBA')}/summary", {"event": str(r.id)})
            if not summ:
                continue
            tot = float(r.home_pts) + float(r.away_pts)
            line = np.nan
            for pc in summ.get("pickcenter") or []:
                if pc.get("overUnder"):
                    line = float(pc["overUnder"])
                    break
            totals.append(tot)
            for nm in _officials(summ):
                per.setdefault(nm, []).append((tot, line))
        avg = float(np.mean(totals)) if totals else np.nan
        # compare each ref to the AVERAGE crew (if every game is going over the total this season,
        # that's the league, not the refs)
        all_resid = [t - (ln if not np.isnan(ln) else avg) for v in per.values() for t, ln in v]
        base = float(np.mean(all_resid)) if all_resid else 0.0
        for nm, v in per.items():
            resid = [t - (ln if not np.isnan(ln) else avg) - base for t, ln in v]
            n = len(resid)
            tab[nm] = (float(np.mean(resid)) * n / (n + REF_SHRINK), n)
    except Exception as err:  # noqa: BLE001
        log_error("referee table", err)
    _REFS.update(t=time.time(), tab=tab)
    return tab


def tonight_crew(g):
    """Tonight's officials for an NBA game: ESPN's game page first, then the NBA's assignments page.
    Remembered per game for 30 minutes (found or not) so a scan asks once per game, not per prop."""
    ck = ("crew", g["id"])
    if ck in _EXT and time.time() - _EXT[ck][0] < 1800:
        return _EXT[ck][1]
    crew = _tonight_crew(g)
    _EXT[ck] = (time.time(), crew)
    return crew


def _tonight_crew(g):
    names = []
    try:
        summ = _get_json(f"{_espn_base('NBA')}/summary", {"event": g["id"]}, ttl_hours=1)
        names = _officials(summ)
    except Exception:  # noqa: BLE001
        names = []
    if names:
        return names
    try:
        import re
        import requests
        k = ("ref_page", str(_day().date()))
        if k not in _EXT or time.time() - _EXT[k][0] > 3600:
            _EXT[k] = (time.time(), "")          # remember a failure too — don't retry every prop
            with _HTTP_SLOTS:
                r = requests.get("https://official.nba.com/referee-assignments/", timeout=10,
                                 headers={"User-Agent": "Mozilla/5.0"})
            _EXT[k] = (time.time(), r.text if r.ok else "")
        html = _EXT[k][1]
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
            cells = [re.sub(r"<[^>]+>", " ", c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)]
            cells = [" ".join(c.split()) for c in cells]
            if len(cells) < 4 or "@" not in cells[0]:
                continue
            away_, home_ = [x.strip().lower() for x in cells[0].split("@", 1)]
            if g["home"]["location"].lower() in home_ and g["away"]["location"].lower() in away_:
                return [re.sub(r"\s*\(#\d+\)", "", c).strip() for c in cells[1:4] if c.strip()]
    except Exception as err:  # noqa: BLE001
        log_error("NBA referee assignments page", err, level="warn")
    return []


def crew_lean(g):
    """(points to add to the projected total, note) for tonight's crew — (0, '') if unknown."""
    try:
        crew = tonight_crew(g)
        if not crew:
            return 0.0, ""
        tab = ref_table()
        known = [(nm, tab[nm]) for nm in crew if nm in tab and tab[nm][1] >= 5]
        if not known:
            return 0.0, f"Refs: {', '.join(crew)} (not enough of their games saved yet)"
        lean = float(np.clip(np.mean([v[0] for _, v in known]) * REF_TRUST, -REF_CAP, REF_CAP))
        who = ", ".join(f"{nm} {v[0]:+.1f} ({v[1]} g)" for nm, v in known)
        return lean, f"Refs: {who} → {lean:+.1f} pts to the total"
    except Exception as err:  # noqa: BLE001
        log_error("referee lean", err)
        return 0.0, ""


def _qb_epa_rating(q, pid, before_key):
    """A QB's EPA per play over his last 30 games (any team) before `before_key` (season, week),
    pulled toward a generic starter (QB_PRIOR_PLAYS plays at QB_PRIOR_EPA)."""
    h = q[(q["player_id"] == pid) & ((q["season"] < before_key[0]) |
                                     ((q["season"] == before_key[0]) & (q["week"] < before_key[1])))]
    h = h.sort_values(["season", "week"]).tail(30)
    plays, epa = float(h["plays"].sum()), float(h["epa"].sum())
    return (epa + QB_PRIOR_PLAYS * QB_PRIOR_EPA) / (plays + QB_PRIOR_PLAYS), plays


def nfl_qb_adjust(team, when):
    """How tonight's starting-QB situation moves this team's expected margin, in points (− = worse).

    The team's rating is built from its recent games, so it already 'contains' whoever started them.
    * Its usual starter is ruled out → the backup's drop × the share of the rating he's in.
    * A better starter who'd been missing is listed back (probable/questionable) → the reverse.
    Size of a QB change = what the closing spreads did, 2013-26 (QB_BASE / QB_MAIN / QB_BACKUP).
    Returns (points, note); (0, '') when nothing changed or the data isn't there."""
    start = _season_start(when)
    stats, _ = _nfl_data([start - 2, start - 1, start])
    tcol = _pick_col(stats, "team|recent_team")
    ncol = _pick_col(stats, "player_display_name|player_name")
    scol = next((c for c in ("sacks_suffered", "sacks") if c in stats.columns), None)
    q = stats[stats["position"].astype(str) == "QB"].copy()
    if "season_type" in q.columns:
        q = q[q["season_type"].astype(str).str.upper().isin(["REG", "POST"])]
    num = lambda c: pd.to_numeric(q[c], errors="coerce").fillna(0) if c and c in q.columns else 0.0  # noqa: E731
    q["plays"] = num("attempts") + num(scol) + num("carries")
    q["epa"] = num("passing_epa") + num("rushing_epa")
    abbr = ESPN_TO_NFLV.get(team.get("abbr", ""), team.get("abbr", ""))
    mine = q[(q[tcol] == abbr) & (q["season"] >= start - 1) & (q["plays"] > 0)]
    cur = mine[mine["season"] == start]
    if cur["week"].nunique() < 2:
        return 0.0, ""
    starters = mine.sort_values("plays").groupby(["season", "week"]).tail(1).sort_values(["season", "week"])
    # how much each starter is 'in' the team's rating (recent games count more, last season 0.6×)
    now_key = (start, int(cur["week"].max()) + 1)
    wk_ago = np.where(starters["season"] == start, now_key[1] - starters["week"],
                      now_key[1] + (19 - starters["week"]) + 30)
    wts = 0.5 ** (wk_ago * 7 / HALF_LIFE_DAYS["NFL"]) * np.where(starters["season"] == start, 1.0, 0.6)
    share = (pd.Series(wts, index=starters.index).groupby(starters["player_id"]).sum() / wts.sum()).to_dict()
    names = mine.drop_duplicates("player_id", keep="last").set_index("player_id")[ncol].to_dict()
    starts_cur = cur.sort_values("plays").groupby("week").tail(1)["player_id"].value_counts()
    main = starts_cur.index[0]                                   # most starts this season
    last = starters["player_id"].iloc[-1]                        # started their latest game
    inj = _team_injuries("NFL", team)
    qbs = list(names.values())

    def chance(pid):
        st = _status_for(names.get(pid, ""), inj, qbs)
        return _play_chance(st) if st else 1.0, st

    def drop(a, b, floor=0.5):
        qa, _ = _qb_epa_rating(q, a, now_key)
        qb_, _ = _qb_epa_rating(q, b, now_key) if b is not None else (QB_PRIOR_EPA, 0)
        d = QB_BASE + QB_MAIN * (qa - QB_AVG) - QB_BACKUP * (qb_ - QB_AVG)
        return float(np.clip(d, floor, 8.0)), qa, qb_

    # the QB tonight if the expected starter can't go: most plays for them this season besides him
    def next_up(pid):
        others = cur[cur["player_id"] != pid].groupby("player_id")["plays"].sum().sort_values(ascending=False)
        return others.index[0] if len(others) else None

    if main == last:
        # the usual starter has been starting: does he play tonight?
        p_main, st_main = chance(main)
        if p_main >= 0.999:
            return 0.0, ""
        backup = next_up(main)
        d, qa, qb_ = drop(main, backup)
        pts = -d * share.get(main, 0.0) * (1 - p_main)
        who = names.get(backup, "an unproven backup") if backup is not None else "an unproven backup"
        note = (f"{names.get(main, 'Starting QB')} {st_main or 'out'} → {who} likely starts: about {pts:+.1f} pts "
                f"(EPA/play {qa:+.2f} vs {qb_:+.2f}; closing spreads since 2013 move ~2.6 pts for an average QB change)")
    else:
        # a fill-in started their latest game; the rating still holds the usual starter's games
        p_main, st_main = chance(main) if _status_for(names.get(main, ""), inj, qbs) else (0.0, "")
        p_last, st_last = chance(last)
        tonight = last
        if p_last < 0.5:                       # the fill-in is hurt too
            tonight = next_up(last) if next_up(last) != main else None
        d, qa, qb_ = drop(main, tonight, floor=-8.0)    # a fill-in can be the BETTER QB
        sh_main = share.get(main, 0.0)
        # main plays (prob p_main): team better than its rating; he doesn't: worse than its rating
        pts = p_main * d * (1 - sh_main) - (1 - p_main) * d * sh_main
        who = names.get(tonight, "an unproven backup") if tonight is not None else "an unproven backup"
        if p_main > 0:
            note = (f"{names.get(main, 'Their usual QB')} ({st_main}) may return after {who} started recently: "
                    f"about {pts:+.1f} pts net (EPA/play {qa:+.2f} vs {qb_:+.2f})")
        else:
            note = (f"{who} starting for {names.get(main, 'the usual QB')}"
                    + (f" ({st_main})" if st_main else "") + f", whose games are still {sh_main:.0%} of the team's "
                    f"rating: about {pts:+.1f} pts (EPA/play {qa:+.2f} vs {qb_:+.2f})")
    if abs(pts) < 0.3:
        return 0.0, ""
    return pts, note


def game_analysis(sport, g, results, R, deep=True):
    """Model + every factor behind it for one game. deep=True adds injury impact
    (basketball) and stadium surface lookups, which take longer the first time."""
    H, A = g["home"], g["away"]
    hn, an = _short(H), _short(A)
    when = g["date"]
    rest_h = _days_since(results, H["id"], when)
    rest_a = _days_since(results, A["id"], when)
    ph, pa = predict_score(R, H["id"], A["id"], g["neutral"], rest_h, rest_a)
    nh, na = predict_score(R, H["id"], A["id"], True, 7, 7)          # neutral, rested
    reasons = []          # (side it favors, text)  side = team abbr, "OVER", "UNDER" or "•"
    ph, pa, ext_note = external_adjust(sport, g, ph, pa)
    if ext_note:
        reasons.append((hn if ph > pa else an, ext_note + f" (blended {EXT_WEIGHT[sport]:.0%} into the score)"))
    if sport == "NBA" and deep and not g.get("completed"):
        lean_, ref_note = crew_lean(g)
        if ref_note:
            ph, pa = ph + lean_ / 2, pa + lean_ / 2
            reasons.append(("OVER" if lean_ > 0.3 else "UNDER" if lean_ < -0.3 else "•", ref_note))

    # 1. who's better
    base = nh - na
    if abs(base) >= 0.5:
        reasons.append((hn if base > 0 else an,
                        f"Season ratings: {hn if base > 0 else an} about {abs(base):.1f} pts better on a neutral court"))
    # 2. home edge, league + team-specific
    if not g["neutral"]:
        hs = R["split"]["home"].get(H["id"], 0.0) if "split" in R else 0.0
        as_ = R["split"]["away"].get(A["id"], 0.0) if "split" in R else 0.0
        txt = f"Home edge: league-wide about {2 * R['home']:.1f} pts"
        if abs(hs) >= 0.3:
            txt += f"; {hn} plays {abs(hs):.1f} pts {'better' if hs > 0 else 'worse'} than usual at home"
        if abs(as_) >= 0.3:
            txt += f"; {an} plays {abs(as_):.1f} pts {'better' if as_ > 0 else 'worse'} than usual on the road"
        reasons.append((hn if 2 * R["home"] + hs - as_ > 0 else an, txt))
    else:
        reasons.append(("•", "Neutral site — no home edge"))

    ctx_h = team_context(sport, H["id"], when, A["id"])
    ctx_a = team_context(sport, A["id"], when, H["id"])
    # 3. records
    if ctx_h.get("games") and ctx_a.get("games"):
        reasons.append(("•", f"Records: {hn} {ctx_h['record']} (home {ctx_h['home_record']}), "
                             f"{an} {ctx_a['record']} (road {ctx_a['away_record']})"))
        try:
            hw, hl = map(int, ctx_h["home_record"].split("-"))
            aw, al = map(int, ctx_a["away_record"].split("-"))
            if hw + hl >= 3 and aw + al >= 3:
                diff = hw / (hw + hl) - aw / (aw + al)
                if abs(diff) >= 0.2:
                    reasons.append((hn if diff > 0 else an,
                                    f"{hn} wins {hw / (hw + hl):.0%} at home vs {an} {aw / (aw + al):.0%} on the road"))
        except (ValueError, ZeroDivisionError):
            pass
        # 4. form
        for t, c in ((hn, ctx_h), (an, ctx_a)):
            reasons.append((t if c["last5_margin"] > c["margin"] + 3 else "•" if abs(c["last5_margin"] - c["margin"]) <= 3
                            else (an if t == hn else hn),
                            f"{t} form: last 10 {c['last10']}, streak {c['streak']}, last 5 avg margin "
                            f"{c['last5_margin']:+.1f} (season {c['margin']:+.1f})"))
        # 5. rest
        txt = f"Rest: {hn} {ctx_h['rest']} day(s), {an} {ctx_a['rest']} day(s)"
        if sport in ("NBA", "CBB"):
            txt += f"; games in last 7 days {hn} {ctx_h['games_last7']}, {an} {ctx_a['games_last7']}"
        tag = "•"
        if sport in ("NBA", "CBB") and (ctx_h["rest"] <= 1) != (ctx_a["rest"] <= 1):
            tag = an if ctx_h["rest"] <= 1 else hn
            txt += f" — {hn if ctx_h['rest'] <= 1 else an} on a back-to-back"
        elif sport in OUTDOOR_SPORTS and abs(ctx_h["rest"] - ctx_a["rest"]) >= 3:
            tag = hn if ctx_h["rest"] > ctx_a["rest"] else an
        reasons.append((tag, txt))
        # 6. head to head
        if ctx_h.get("h2h"):
            reasons.append((hn if ctx_h["h2h_margin"] > 0 else an,
                            f"Already met this season: {hn} {ctx_h['h2h']}, avg margin {ctx_h['h2h_margin']:+.1f}"))
        # totals: what the two teams score/allow
        simple_total = (ctx_h["ppg"] + ctx_a["opp_ppg"]) / 2 + (ctx_a["ppg"] + ctx_h["opp_ppg"]) / 2
        if not np.isnan(g["total_line"]):
            reasons.append(("OVER" if simple_total > g["total_line"] + 2 else "UNDER"
                            if simple_total < g["total_line"] - 2 else "•",
                            f"Scoring: {hn} {ctx_h['ppg']:.1f} for / {ctx_h['opp_ppg']:.1f} against, "
                            f"{an} {ctx_a['ppg']:.1f} / {ctx_a['opp_ppg']:.1f} → simple total {simple_total:.1f} "
                            f"vs line {g['total_line']:.1f}"))
        if abs(ctx_h["streak_n"]) >= 4 or abs(ctx_a["streak_n"]) >= 4:
            reasons.append(("•", "Note: long win/loss streaks on their own predict little — the ratings above "
                                 "already count those games"))

    # 7. injuries
    imp_h = imp_a = 0.0
    for t, side_ in ((H, "home"), (A, "away")):
        if deep:
            imp, notes = injury_impact(sport, t, when)
        else:
            inj = _team_injuries(sport, t)
            outs = inj[inj["status"].str.lower().isin(["out", "doubtful"])] if len(inj) else inj
            imp, notes = 0.0, [f"{r.player} ({r.pos or '?'}) {r.status}" for r in outs.itertuples()] if len(outs) else []
        if side_ == "home":
            imp_h = imp
        else:
            imp_a = imp
        if notes:
            other = an if side_ == "home" else hn
            reasons.append((other if imp >= 1 else "•",
                            f"{_short(t)} injuries: " + "; ".join(notes[:5]) + (f" — model takes off {imp:.1f} pts"
                                                                                 if imp >= 0.5 else "")))
            if sport == "CFB" and any("(QB)" in n_ for n_ in notes):
                reasons.append((other, f"⚠️ {_short(t)} has a QB listed out — check who starts; that's often worth "
                                       "several points and is NOT in the model"))
    ph -= imp_h
    pa -= imp_a
    # NFL starting QB: who starts tonight vs who's in the team's rating (live games only — old injury
    # reports aren't saved, so the season replay can't know)
    qb_h = qb_a = 0.0
    if sport == "NFL" and not g.get("completed"):
        for t, side_ in ((H, "home"), (A, "away")):
            try:
                pts_, note_ = nfl_qb_adjust(t, when)
            except Exception as err:  # noqa: BLE001
                log_error("NFL QB adjustment", err, level="warn")
                pts_, note_ = 0.0, ""
                inj_ = _team_injuries(sport, t)
                if len(inj_) and (inj_["pos"].astype(str).str.upper() == "QB").any() and \
                        inj_[inj_["pos"].astype(str).str.upper() == "QB"]["status"].str.lower().isin(["out", "doubtful"]).any():
                    note_ = (f"⚠️ {_short(t)} has a QB listed out — check who starts (couldn't size it: "
                             f"{str(err)[:60]})")
            if side_ == "home":
                qb_h = pts_
            else:
                qb_a = pts_
            if note_:
                other = an if side_ == "home" else hn
                me_ = hn if side_ == "home" else an
                reasons.append(((me_ if pts_ > 0 else other) if abs(pts_) >= 0.3 else "•",
                                f"{_short(t)} QB: {note_}"))
        # a QB change moves the margin by the full amount and the total by about half
        ph += 0.75 * qb_h - 0.25 * qb_a
        pa += 0.75 * qb_a - 0.25 * qb_h

    # 8. weather + stadium
    wx = football_weather(g) if sport in OUTDOOR_SPORTS else None
    # a dome's small scoring bump only for games still to come (the season replay has no forecasts either)
    wf = weather_factors(wx, sport, indoor=bool(g.get("indoor")) and not g.get("completed"))
    ph += wf["total_pts"] / 2
    pa += wf["total_pts"] / 2
    tp_ = wf["total_pts"]
    if wx:
        reasons.append(("UNDER" if tp_ <= -0.5 else "OVER" if tp_ >= 0.5 else "•",
                        f"Weather at kickoff: {wx['temp']:.0f}°F, wind {wx['wind']:.0f} mph (gusts {wx['gust']:.0f}), "
                        f"precip chance {wx['precip_prob']:.0f}%"
                        + (f" → total {tp_:+.1f}" if wf["notes"] or abs(tp_) >= 0.1 else "")))
    elif sport in OUTDOOR_SPORTS:
        reasons.append(("OVER" if tp_ >= 0.5 else "•",
                        ("Weather: indoors / roof" + (f" → total {tp_:+.1f} (no wind: domes score a bit more)"
                                                      if abs(tp_) >= 0.1 else ""))
                        if g.get("indoor") else "Weather: no forecast yet (too far out)"))
    if deep or sport in OUTDOOR_SPORTS:
        v = venue_info(sport, g["id"], g.get("venue_id", ""))
        bits = [v.get("name") or g.get("venue") or ""]
        if sport in OUTDOOR_SPORTS and v.get("grass") is not None:
            surf = "grass" if v["grass"] else "turf"
            bits.append(surf)
            for t, c in ((hn, ctx_h), (an, ctx_a)):
                if c.get(f"{surf}_record"):
                    bits.append(f"{t} {c[f'{surf}_record']} on {surf} ({c[f'{surf}_margin']:+.1f})")
        if v.get("elevation_ft") and v["elevation_ft"] >= 4000:
            bits.append(f"altitude {v['elevation_ft']:,} ft — tough on visitors")
            reasons.append((hn, "Stadium: " + ", ".join(b for b in bits if b)))
        elif len(bits) > 1 or bits[0]:
            reasons.append(("•", "Stadium: " + ", ".join(b for b in bits if b)))

    m = _game_probs(sport, g, ph, pa)
    m.update({"rest_home": rest_h, "rest_away": rest_a, "weather": wx, "weather_notes": wf["notes"],
              "ctx_home": ctx_h, "ctx_away": ctx_a, "inj_home": imp_h, "inj_away": imp_a,
              "qb_home": qb_h, "qb_away": qb_a})

    # 9. the bets
    bets = []
    if not np.isnan(g["home_spread"]):
        model_line = -m["margin"]
        home_side = m["p_home_cover"] >= 0.5
        p = m["p_home_cover"] if home_side else 1 - m["p_home_cover"]
        line_ = g["home_spread"] if home_side else -g["home_spread"]
        gap = abs(model_line - g["home_spread"])
        bets.append({"market": "SPREAD", "pick": hn if home_side else an, "line": line_, "prob": p,
                     "gap": gap, "ok": gap >= EDGE_TO_FLAG[sport] and p >= TEAM_MIN_PROB,
                     "label": f"{hn if home_side else an} {line_:+.1f}",
                     "why": f"model line {hn} {model_line:+.1f} vs market {hn} {g['home_spread']:+.1f} "
                            f"(blended {hn} {-m['margin_blend']:+.1f})"
                            + (f"; lands exactly on the number (push) {m['p_push']:.0%} of the time"
                               if m.get("p_push", 0) >= 0.01 else "")})
    if not np.isnan(g["total_line"]):
        over = m["p_over"] >= 0.5
        p = m["p_over"] if over else 1 - m["p_over"]
        gap = abs(m["total"] - g["total_line"])
        bets.append({"market": "TOTAL", "pick": "OVER" if over else "UNDER", "line": g["total_line"], "prob": p,
                     "gap": gap, "ok": gap >= EDGE_TO_FLAG[sport] and p >= TEAM_MIN_PROB,
                     "label": f"{'Over' if over else 'Under'} {g['total_line']:.1f}",
                     "why": f"model total {m['total']:.1f} vs market {g['total_line']:.1f} "
                            f"(blended {m['total_blend']:.1f})"})
    if not np.isnan(m["mkt_home_win"]):
        edge = m["p_home_win"] - m["mkt_home_win"]
        home_side = edge > 0
        p = m["p_home_win"] if home_side else 1 - m["p_home_win"]
        ml = g["home_ml"] if home_side else g["away_ml"]
        bets.append({"market": "ML", "pick": hn if home_side else an, "line": ml, "prob": p,
                     "gap": abs(edge), "ok": abs(edge) >= 0.03 and p >= 0.40,
                     "label": f"{hn if home_side else an} ML ({ml:+.0f})",
                     "why": f"model alone {(m['p_home_win_model'] if home_side else 1 - m['p_home_win_model']):.0%}, "
                            f"blended {p:.0%} vs market {(m['mkt_home_win'] if home_side else 1 - m['mkt_home_win']):.0%}"})
    return {"game": g, "model": m, "reasons": reasons, "bets": bets, "home": hn, "away": an}


def _print_reasons(reasons, title="WHY"):
    print(f"\n{title}:")
    for tag, text in reasons:
        mark = "•" if tag == "•" else f"[{tag}]"
        print(f"  {mark:9s} {text}")


def backtest_teams(sport, results, days=21):
    """Walk forward over recent game days: fit only on earlier games, predict, grade."""
    cur = results[results["season"] == results["season"].max()]
    if cur.empty:
        return None
    dates = sorted(cur["date"].dt.normalize().unique())[-days:]
    recs = []
    for d in dates:
        d = pd.Timestamp(d)
        try:
            R = fit_ratings(sport, results, d)
        except ValueError:
            continue
        for r in cur[cur["date"].dt.normalize() == d].itertuples(index=False):
            ph, pa = predict_score(R, r.home_id, r.away_id, r.neutral, r.home_rest, r.away_rest)
            m, actual = ph - pa, r.home_pts - r.away_pts
            rec = {"win_ok": float((m > 0) == (actual > 0)) if actual != 0 else np.nan,
                   "margin_err": abs(m - actual), "total_err": abs(ph + pa - r.home_pts - r.away_pts),
                   "ats": np.nan, "ats_strong": np.nan, "ou": np.nan}
            if not np.isnan(r.home_spread) and actual + r.home_spread != 0:
                edge = m + r.home_spread
                rec["ats"] = float((edge > 0) == (actual + r.home_spread > 0))
                if abs(edge) >= EDGE_TO_FLAG[sport]:
                    rec["ats_strong"] = rec["ats"]
            real_total = r.home_pts + r.away_pts
            if not np.isnan(r.total_line) and real_total != r.total_line:
                rec["ou"] = float(((ph + pa) > r.total_line) == (real_total > r.total_line))
            recs.append(rec)
    return pd.DataFrame(recs).astype(float) if recs else None


def _print_team_backtest(bt, days):
    if bt is None or bt.empty:
        print("\n(Backtest: not enough finished games yet.)")
        return
    print(f"\nBacktest — last {days} game days, {len(bt)} games, fit only on earlier games:")
    print(f"  Picked the winner:     {bt['win_ok'].mean():.0%}")
    print(f"  Average margin miss:   {bt['margin_err'].mean():.1f} pts   total miss: {bt['total_err'].mean():.1f}")
    for col, label in (("ats", "Against the spread"), ("ats_strong", "ATS, big-edge picks only"),
                       ("ou", "Over/under")):
        s = bt[col].dropna()
        if len(s) >= 5:
            print(f"  {label + ':':22s} {s.mean():.0%}  ({len(s)} games; need 52.4% to profit at -110)")
    if bt["ats"].dropna().empty:
        print("  (ESPN didn't keep old lines for these games, so no against-the-spread grade.)")


# ===================================================== REAL BACKTEST =====
# ESPN keeps the sportsbook's opening and closing lines on each finished game's page
# ("pickcenter"). That lets the game model be replayed day by day and graded against
# the REAL closing spread, total and moneyline — free. For the NFL the free nflverse
# schedule (closing lines back to 1999) fills in when ESPN's page doesn't have them.

def _line_val(x):
    t = str(x if x is not None else "").strip().lower().lstrip("ou+")
    if t in ("even", "pk", "pick", "ev"):
        return 0.0
    return _num(t)


def _dig(d, *path):
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _nfl_sched(season):
    key = ("nfl_sched", season)
    if key not in _cache:
        import nflreadpy as nfl
        df = _retry(lambda: nfl.load_schedules([season]))
        _cache[key] = df.to_pandas() if hasattr(df, "to_pandas") else df
    return _cache[key]


def historical_lines(sport, event_id, row=None):
    """Opening + closing spread (home side), total and moneylines for one game."""
    key = ("hlines", sport, str(event_id))
    if key in _cache:
        return _cache[key]
    out, final = None, False
    try:
        summ = _get_json(f"{_espn_base(sport)}/summary", {"event": event_id}, ttl_hours=None)
        final = _summary_final(summ)
        for pc in summ.get("pickcenter") or []:
            ps, tot, ml = pc.get("pointSpread") or {}, pc.get("total") or {}, pc.get("moneyline") or {}
            o = {"provider": _dig(pc, "provider", "name") or "",
                 "spread_open": _line_val(_dig(ps, "home", "open", "line")),
                 "spread_close": _line_val(_dig(ps, "home", "close", "line")),
                 "spread_odds_home": _line_val(_dig(ps, "home", "close", "odds")),
                 "spread_odds_away": _line_val(_dig(ps, "away", "close", "odds")),
                 "total_open": _line_val(_dig(tot, "over", "open", "line")),
                 "total_close": _line_val(_dig(tot, "over", "close", "line")),
                 "over_odds": _line_val(_dig(tot, "over", "close", "odds")),
                 "under_odds": _line_val(_dig(tot, "under", "close", "odds")),
                 "ml_home_open": _line_val(_dig(ml, "home", "open", "odds")),
                 "ml_home_close": _line_val(_dig(ml, "home", "close", "odds")),
                 "ml_away_open": _line_val(_dig(ml, "away", "open", "odds")),
                 "ml_away_close": _line_val(_dig(ml, "away", "close", "odds"))}
            if np.isnan(o["spread_close"]):
                o["spread_close"] = _num(pc.get("spread"))
            if np.isnan(o["total_close"]):
                o["total_close"] = _num(pc.get("overUnder"))
            if not (np.isnan(o["spread_close"]) and np.isnan(o["total_close"])):
                out = o
                break
    except RuntimeError:
        pass
    if out is None and sport == "NFL" and row is not None:      # nflverse fallback
        try:
            sch = _nfl_sched(int(row["season"]))
            ha = ESPN_TO_NFLV.get(str(row["home_abbr"]), str(row["home_abbr"]))
            day = str(pd.Timestamp(row["date"]).tz_localize("UTC").tz_convert("America/New_York").date())
            hit = sch[(sch["home_team"] == ha) & (sch["gameday"].astype(str) == day)]
            if len(hit):
                h = hit.iloc[0]
                sl = _num(h.get("spread_line"))
                out = {"provider": "nflverse close", "spread_open": np.nan,
                       "spread_close": -sl if not np.isnan(sl) else np.nan,     # nflverse: + = home favored
                       "spread_odds_home": _num(h.get("home_spread_odds")), "spread_odds_away": _num(h.get("away_spread_odds")),
                       "total_open": np.nan, "total_close": _num(h.get("total_line")),
                       "over_odds": _num(h.get("over_odds")), "under_odds": _num(h.get("under_odds")),
                       "ml_home_open": np.nan, "ml_home_close": _num(h.get("home_moneyline")),
                       "ml_away_open": np.nan, "ml_away_close": _num(h.get("away_moneyline"))}
        except Exception:  # noqa: BLE001
            out = None
    if final or out is not None and out.get("provider") == "nflverse close":
        _cache[key] = out          # closing lines are only "closing" once the game is over
    return out


def _payout(odds):
    """Profit per 1 unit risked at American odds (default -110)."""
    o = _num(odds)
    if np.isnan(o) or o == 0:
        o = -110.0
    return 100 / -o if o < 0 else o / 100


def backtest_real(sport, include_last=False, strictness="Normal", progress=None, skip_days=14):
    """Replay the season: each game day, fit ratings on earlier games only, make the
    picks the app would have made, and grade them against the REAL closing lines."""
    sport = sport.upper()
    lvl = STRICTNESS.get(strictness, STRICTNESS["Normal"])
    when = _day()
    _PROGRESS.update(fn=progress, lo=0.0, hi=0.3)
    results = season_results(sport, when, include_last=include_last, full_last=include_last)
    if results.empty:
        raise ValueError("No finished games to test yet.")
    # skip the first couple of weeks of each season — not enough games to rate teams yet
    starts = results.groupby("season")["date"].transform("min")
    elig = results[results["date"] >= starts + pd.Timedelta(days=skip_days)].copy()
    _PROGRESS.update(lo=0.3, hi=0.7)
    rows_ = [r for _, r in elig.iterrows()]
    done = [0]

    def get_lines(r):
        out = historical_lines(sport, r["id"], r)
        with _LOCK:
            done[0] += 1
            if done[0] % 20 == 0:
                _report(done[0] / len(rows_), f"Getting closing lines — {done[0]} of {len(rows_)} games")
        return out
    lines = dict(zip(elig["id"], _parallel(get_lines, rows_)))
    _PROGRESS.update(lo=0.7, hi=1.0)
    recs = []
    dates = sorted(elig["date"].dt.normalize().unique())
    for di, d in enumerate(dates):
        _report(di / len(dates), f"Replaying day {di + 1} of {len(dates)}")
        d = pd.Timestamp(d)
        try:
            R = fit_ratings(sport, results, d)
        except ValueError:
            continue
        for r in elig[elig["date"].dt.normalize() == d].itertuples(index=False):
            L = lines.get(r.id)
            if not isinstance(L, dict):
                continue
            g = {"home_spread": L["spread_close"], "total_line": L["total_close"],
                 "home_ml": L["ml_home_close"], "away_ml": L["ml_away_close"]}
            ph, pa = predict_score(R, r.home_id, r.away_id, r.neutral, r.home_rest, r.away_rest)
            m = _game_probs(sport, g, ph, pa)
            actual = r.home_pts - r.away_pts
            real_total = r.home_pts + r.away_pts
            base = {"date": d, "season": r.season, "game": f"{r.away_abbr} @ {r.home_abbr}",
                    # raw numbers kept so the replay can LEARN corrections, not just grade
                    "mm": m["margin"], "mt": m["total"], "sl": g["home_spread"], "tl": g["total_line"],
                    "act": actual, "rt": real_total, "mkt": m["mkt_home_win"],
                    "mlh": L["ml_home_close"], "mla": L["ml_away_close"], "soh": L["spread_odds_home"],
                    "soa": L["spread_odds_away"], "oo": L["over_odds"], "uo": L["under_odds"]}
            if not np.isnan(g["home_spread"]):
                home_side = m["p_home_cover"] >= 0.5
                p = m["p_home_cover"] if home_side else 1 - m["p_home_cover"]
                gap = abs(-m["margin"] - g["home_spread"])
                v = actual + g["home_spread"]
                res = "PUSH" if v == 0 else ("WIN" if (v > 0) == home_side else "LOSS")
                odds = L["spread_odds_home"] if home_side else L["spread_odds_away"]
                moved = np.nan
                if not np.isnan(L["spread_open"]) and L["spread_open"] != L["spread_close"]:
                    moved = float((L["spread_close"] < L["spread_open"]) == home_side)
                recs.append(dict(base, market="SPREAD", prob=p, gap=gap, result=res, odds=odds, moved=moved,
                                 ok=gap >= EDGE_TO_FLAG[sport] * lvl["edge"] and p >= lvl["team"]))
            if not np.isnan(g["total_line"]):
                over = m["p_over"] >= 0.5
                p = m["p_over"] if over else 1 - m["p_over"]
                gap = abs(m["total"] - g["total_line"])
                res = "PUSH" if real_total == g["total_line"] else (
                    "WIN" if (real_total > g["total_line"]) == over else "LOSS")
                odds = L["over_odds"] if over else L["under_odds"]
                moved = np.nan
                if not np.isnan(L["total_open"]) and L["total_open"] != L["total_close"]:
                    moved = float((L["total_close"] > L["total_open"]) == over)
                recs.append(dict(base, market="TOTAL", prob=p, gap=gap, result=res, odds=odds, moved=moved,
                                 ok=gap >= EDGE_TO_FLAG[sport] * lvl["edge"] and p >= lvl["team"]))
            if not (np.isnan(m["mkt_home_win"]) or actual == 0):
                edge = m["p_home_win"] - m["mkt_home_win"]
                home_side = edge > 0
                p = m["p_home_win"] if home_side else 1 - m["p_home_win"]
                odds = L["ml_home_close"] if home_side else L["ml_away_close"]
                res = "WIN" if (actual > 0) == home_side else "LOSS"
                recs.append(dict(base, market="ML", prob=p, gap=abs(edge), result=res, odds=odds, moved=np.nan,
                                 ok=abs(edge) >= lvl["ml"] and p >= 0.40))
    _PROGRESS.update(fn=None)
    if not recs:
        raise ValueError("ESPN didn't have closing lines for these games, so there's nothing to grade.")
    df = pd.DataFrame(recs)
    df["units"] = np.where(df["result"] == "WIN", [_payout(o) for o in df["odds"]],
                           np.where(df["result"] == "LOSS", -1.0, 0.0))
    summary = {"sport": sport, "strictness": strictness, "games": int(elig["id"].nunique()),
               "with_lines": int(sum(isinstance(v, dict) for v in lines.values())),
               "from": str(pd.Timestamp(dates[0]).date()), "to": str(pd.Timestamp(dates[-1]).date()),
               "markets": {}, "buckets": {}, "df": df}
    for mk in ("SPREAD", "TOTAL", "ML"):
        sub = df[df["market"] == mk]
        picks = sub[sub["ok"]]
        graded = picks[picks["result"] != "PUSH"]
        all_g = sub[sub["result"] != "PUSH"]
        mv = picks["moved"].dropna()
        summary["markets"][mk] = {
            "picks": len(picks), "wins": int((graded["result"] == "WIN").sum()),
            "losses": int((graded["result"] == "LOSS").sum()), "pushes": int((picks["result"] == "PUSH").sum()),
            "win_pct": float((graded["result"] == "WIN").mean()) if len(graded) else np.nan,
            "units": float(picks["units"].sum()), "roi": float(picks["units"].sum() / len(picks)) if len(picks) else np.nan,
            "all_games_win_pct": float((all_g["result"] == "WIN").mean()) if len(all_g) else np.nan,
            "all_games": len(all_g),
            "moved_with": float(mv.mean()) if len(mv) else np.nan, "moved_n": len(mv)}
        if mk != "ML":
            cuts = [0, 1.5, 3, 4.5, 6, 99] if sport in ("NBA", "CBB") else [0, 1.5, 2.5, 4, 6, 99]
            sub2 = all_g.assign(b=pd.cut(all_g["gap"], cuts))
            summary["buckets"][mk] = [(f"{b_.left:g}–{b_.right:g}" if b_.right < 50 else f"{b_.left:g}+",
                                       len(grp), float((grp["result"] == "WIN").mean()))
                                      for b_, grp in sub2.groupby("b", observed=True) if len(grp)]
    _LAST["backtest"] = summary
    lines_ = [f"REAL BACKTEST — {sport}, {summary['from']} to {summary['to']} ({strictness})",
              f"{summary['with_lines']} of {summary['games']} games had closing lines to grade against",
              "Break-even at -110 is 52.4%."]
    for mk, v in summary["markets"].items():
        if not v["picks"]:
            lines_.append(f"\n{mk}: no picks cleared the bar")
            continue
        lines_.append(f"\n{mk}: {v['wins']}-{v['losses']}" + (f"-{v['pushes']}" if v["pushes"] else "")
                      + f"  {v['win_pct']:.1%}   units {v['units']:+.1f}  ROI {v['roi']:+.1%}")
        lines_.append(f"  every game, model's side: {v['all_games_win_pct']:.1%} of {v['all_games']}")
        if v["moved_n"]:
            lines_.append(f"  line moved toward the pick {v['moved_with']:.0%} of the time ({v['moved_n']})")
    print("\n".join(lines_))
    print("\nNote: injuries aren't in this replay (old injury reports aren't saved), so the live model "
          "with injury impact may do a bit better or worse.")
    return summary


def predict_game(sport, team, opponent=None, date=None, show_backtest=True):
    """Full breakdown for one game. team/opponent: abbreviation or school name."""
    fresh_memory()
    sport = sport.upper()
    when = _day(date)
    g, _ = find_game(sport, when, team, opponent)
    if g is None:
        raise ValueError(f"No {sport} game found for {team} on {when.date()}.")
    if not g["completed"]:
        g = apply_book_lines(sport, [g])[0]
    results = season_results(sport, when)
    R = fit_ratings(sport, results, g["date"])
    ga = game_analysis(sport, g, results, R, deep=True)
    m, hn, an = ga["model"], ga["home"], ga["away"]
    H, A = g["home"], g["away"]

    print(f"\n[{sport}] {A['name']} @ {H['name']}" + ("  (neutral site)" if g["neutral"] else ""))
    print(f"Start (UTC): {g['date']:%a %b %d %H:%M}   {g.get('venue') or ''}")
    print("-" * 64)
    print(f"Model score:    {hn} {m['home_pts']:.1f}  —  {an} {m['away_pts']:.1f}   "
          f"(blended with market: {hn} {-m['margin_blend']:+.1f}, total {m['total_blend']:.1f})")
    print(f"Win chance:     {hn} {m['p_home_win']:.0%}   {an} {1 - m['p_home_win']:.0%}"
          + (f"   (market {hn} {m['mkt_home_win']:.0%})" if not np.isnan(m["mkt_home_win"]) else ""))
    print("\nBETS:")
    if not ga["bets"]:
        print("  No market lines posted yet.")
    for b in ga["bets"]:
        print(f"  {b['market']:6s} {b['label']:22s} {b['prob']:.0%}   {b['why']}" + ("   ✅" if b["ok"] else ""))
    _print_reasons(ga["reasons"])
    best = [b for b in ga["bets"] if b["ok"]]
    if best:
        b = max(best, key=lambda x: x["prob"])
        print(f"\n→ BEST BET: {b['label']} ({b['market']}) — {b['prob']:.0%}")
    else:
        print("\n→ No bet clears the bar here. Pass.")
    print("\n✅ = edge big enough to consider (spread/total: model line at least "
          f"{EDGE_TO_FLAG[sport]} pts off and 55%+; moneyline: 4%+ better than the market).")
    _LAST["game"] = {"sport": sport, "ga": ga}
    if show_backtest:
        _print_team_backtest(backtest_teams(sport, results), 21)
    return ga


def prefetch_teams(sport, games, when):
    """Download every team's schedule for a slate at once (college slates can have 100+ teams)."""
    ids = list(dict.fromkeys([g["home"]["id"] for g in games] + [g["away"]["id"] for g in games]))
    ss = _season_start(when)
    _report(0, f"{sport}: downloading {len(ids)} team schedules")
    _parallel(lambda tid: team_schedule(sport, tid, ss), ids)


def team_picks(sport, date=None, min_prob=0.55, deep=False):
    """Every game on a date with model vs market, best edges first."""
    fresh_memory()
    sport = sport.upper()
    when = _day(date)
    games = [g for g in (_parse_event(e) for e in espn_scoreboard(sport, when)) if g and not g["completed"]]
    games = apply_book_lines(sport, games)
    if not games:
        print(f"No upcoming {sport} games on {when.date()}.")
        return pd.DataFrame()
    results = season_results(sport, when)
    R = fit_ratings(sport, results, when)
    prefetch_teams(sport, games, when)
    rows = []
    for g in games:
        ga = game_analysis(sport, g, results, R, deep=deep)
        m = ga["model"]
        row = {"game": f"{ga['away']} @ {ga['home']}", "model score": f"{m['away_pts']:.0f}-{m['home_pts']:.0f}",
               "winner": ga["home"] if m["p_home_win"] >= 0.5 else ga["away"],
               "win %": round(100 * max(m["p_home_win"], 1 - m["p_home_win"]))}
        for b in ga["bets"]:
            if b["market"] == "ML":
                continue
            row[f"{b['market'].lower()} pick"] = b["label"]
            row[f"{b['market'].lower()} %"] = f"{round(100 * b['prob'])}{' ★' if b['ok'] else ''}"
        tagged = [t for t, _ in ga["reasons"] if t != "•"]
        row["reasons"] = f"{ga['home']} {tagged.count(ga['home'])} / {ga['away']} {tagged.count(ga['away'])}"
        row["_best"] = max([b["prob"] for b in ga["bets"] if b["market"] != "ML"] or [m["p_home_win"]])
        rows.append(row)
    df = pd.DataFrame(rows).sort_values("_best", ascending=False).drop(columns="_best").fillna("")
    print(f"\n=== {sport} game picks for {when.date()} (★ = clears the bar) ===")
    print(df.to_string(index=False))
    print("\n'reasons' = how many factors point to each team. Break down one game to see them all"
          + ("" if deep else " (and injury impact)") + ".")
    return df


# ===================================================== PLAYER LOADERS =====

# ----- ESPN team helpers (work from Google Colab; NBA.com blocks cloud servers)

def _espn_base(sport):
    return f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_PATH[sport]}"


def _team_dict(t):
    return {"id": str(t.get("id")), "abbr": t.get("abbreviation", "") or "",
            "name": t.get("displayName", "") or "", "short": t.get("shortDisplayName", "") or "",
            "location": t.get("location", "") or ""}


def espn_teams(sport):
    params = {"limit": 1000}
    if sport in ESPN_GROUPS:
        params["groups"] = ESPN_GROUPS[sport]
    data = _get_json(f"{_espn_base(sport)}/teams", params, ttl_hours=168)
    out = []
    for sp in data.get("sports", []) or []:
        for lg in sp.get("leagues", []) or []:
            for t in lg.get("teams", []) or []:
                out.append(_team_dict(t.get("team", t)))
    return out


def espn_team(sport, query):
    if not query:
        return None
    teams = espn_teams(sport)
    for strict in (True, False):
        for t in teams:
            if _team_matches(t, query, strict):
                return t
    return None


def team_schedule(sport, team_id, season_start):
    """A team's games for one season (ESPN). Dates in US Eastern."""
    key = ("sched", sport, str(team_id), season_start)
    if key in _cache:
        return _cache[key]
    season = season_start + 1 if sport in ("NBA", "CBB") else season_start
    past = season_start < _season_start()
    data = _get_json(f"{_espn_base(sport)}/teams/{team_id}/schedule", {"season": season},
                     ttl_hours=None if past else 3)
    rows = []
    for ev in data.get("events", []) or []:
        comp = (ev.get("competitions") or [{}])[0]
        sides = {c.get("homeAway"): c for c in comp.get("competitors", []) or []}
        if "home" not in sides or "away" not in sides:
            continue
        me = "home" if str(sides["home"].get("team", {}).get("id")) == str(team_id) else "away"
        op = "away" if me == "home" else "home"

        def score(c):
            sc = c.get("score")
            return _num(sc.get("value") if isinstance(sc, dict) else sc)
        ot = sides[op].get("team", {}) or {}
        venue = comp.get("venue") or {}
        rows.append({
            "id": str(ev.get("id")),
            "date": pd.to_datetime(ev.get("date"), utc=True).tz_convert("America/New_York").tz_localize(None),
            "home": int(me == "home" and not comp.get("neutralSite")),
            "neutral": bool(comp.get("neutralSite")),
            "opp_id": str(ot.get("id")), "opp": ot.get("abbreviation") or ot.get("displayName") or "?",
            "pts_for": score(sides[me]), "pts_against": score(sides[op]),
            "venue_id": str(venue.get("id") or ""), "indoor": venue.get("indoor"),
            "completed": bool(((comp.get("status") or ev.get("status") or {}).get("type") or {}).get("completed"))})
    df = pd.DataFrame(rows, columns=["id", "date", "home", "neutral", "opp_id", "opp", "pts_for",
                                     "pts_against", "venue_id", "indoor", "completed"])
    _cache[key] = df
    return df


def _team_points(sport, team_id, season_start, col):
    if not team_id:
        return np.nan
    try:
        sc = team_schedule(sport, team_id, season_start)
    except RuntimeError:
        return np.nan
    vals = sc.loc[sc["completed"], col].dropna()
    return float(vals.mean()) if len(vals) >= 2 else np.nan


def _allowed(sport, team_id, season_start):
    """Points a team gives up per game — the opponent-strength number for most sports."""
    return _team_points(sport, team_id, season_start, "pts_against")


def _scored(sport, team_id, season_start):
    return _team_points(sport, team_id, season_start, "pts_for")


def allowed_rank(sport, team_id, season_start):
    """1 = gives up the most points per game. NBA/NFL only (college has too many teams)."""
    if sport not in ("NBA", "NFL") or not team_id:
        return None
    key = ("allowed_rank", sport, season_start)
    if key not in _cache:
        teams_ = espn_teams(sport)
        res_ = _parallel(lambda t: _allowed(sport, t["id"], season_start), teams_)
        vals = {t["id"]: v for t, v in zip(teams_, res_) if not isinstance(v, Exception) and not np.isnan(v)}
        _cache[key] = sorted(vals, key=vals.get, reverse=True)
    order = _cache[key]
    return (order.index(str(team_id)) + 1, len(order)) if str(team_id) in order else None


def _allowed_by_name(sport, name, season_start):
    key = ("allowed_name", sport, str(name), season_start)
    if key not in _cache:
        t = espn_team(sport, name)
        _cache[key] = _allowed(sport, t["id"], season_start) if t else np.nan
    return _cache[key]


def espn_box(sport, event_id):
    """Box score of one finished game: {team_id: [player rows]}. Kept in memory after
    the first read, so scanning hundreds of props doesn't re-read the same files."""
    key = ("box", sport, str(event_id))
    if key in _cache:
        return _cache[key]
    data = _get_json(f"{_espn_base(sport)}/summary", {"event": event_id}, ttl_hours=None)
    out = {}
    for tp in (data.get("boxscore") or {}).get("players", []) or []:
        rows = []
        for st in tp.get("statistics", []) or []:
            names = [str(n).upper() for n in (st.get("names") or st.get("labels") or [])]
            for a in st.get("athletes", []) or []:
                stats = a.get("stats") or []
                ath = a.get("athlete") or {}
                pos = ath.get("position") or {}
                rec = {"name": ath.get("displayName", ""),
                       "dnp": bool(a.get("didNotPlay")) or not stats,
                       "starter": bool(a.get("starter")),
                       "pos": (pos.get("abbreviation", "") if isinstance(pos, dict) else str(pos or "")).upper()}
                rec.update(dict(zip(names, stats)))
                rows.append(rec)
        out[str((tp.get("team") or {}).get("id"))] = rows
    if _summary_final(data):          # a box from before/during the game is not kept in memory
        _cache[key] = out
    return out


# ----- basketball defense by stat + pace, from box scores

_TOT_KEYS = ("PTS", "REB", "AST", "3PM", "STL", "BLK", "TO", "FGA", "FTA", "OREB")
_LEAGUE_TOT = {}   # sport -> {(event, team): totals} — every team-game we've seen, for league averages
_LEAGUE_POS = {}   # sport -> {(event, team, group): totals for that position group}
_POS_KEYS = ("PTS", "REB", "AST", "3PM", "STL", "BLK", "TO")


def pos_group(pos):
    """G / F / C from ESPN's position (PG, SG, G, SF, PF, F, C, G-F …)."""
    p_ = str(pos or "").upper()
    if not p_:
        return ""
    if p_.startswith("C") or p_ in ("F-C", "FC"):
        return "C"
    if p_[0] in "PS" and p_.endswith("G") or p_.startswith("G"):
        return "G"
    if p_[0] in "SPF":
        return "F"
    return ""


def team_box_totals(sport, event_id):
    """{team_id: team totals} for one finished game."""
    out = {}
    for tid, rows in espn_box(sport, event_id).items():
        tot = dict.fromkeys(_TOT_KEYS, 0.0)
        for r in rows:
            if r["dnp"]:
                continue
            v = _bb_values(r)
            for k in ("PTS", "REB", "AST", "3PM", "STL", "BLK", "TO"):
                tot[k] += v[k]
            tot["FGA"] += _num(str(r.get("FG", "0-0")).split("-")[-1]) or 0.0
            tot["FTA"] += _num(str(r.get("FT", "0-0")).split("-")[-1]) or 0.0
            o = _num(r.get("OREB"))
            tot["OREB"] += 0.0 if np.isnan(o) else o
        tot["POSS"] = tot["FGA"] - tot["OREB"] + tot["TO"] + 0.44 * tot["FTA"]
        bypos = {}
        for r in rows:
            if r["dnp"]:
                continue
            grp = pos_group(r.get("pos"))
            if not grp:
                continue
            v = _bb_values(r)
            d = bypos.setdefault(grp, dict.fromkeys(_POS_KEYS, 0.0))
            for k in _POS_KEYS:
                d[k] += v[k]
        tot["BYPOS"] = bypos
        out[tid] = tot
        with _LOCK:
            _LEAGUE_TOT.setdefault(sport, {})[(str(event_id), tid)] = tot
            for grp, d in bypos.items():
                _LEAGUE_POS.setdefault(sport, {})[(str(event_id), tid, grp)] = d
    return out


def team_profile(sport, team_id, season_start, when):
    """What a team allows per game in every stat, and its pace (possessions)."""
    key = ("profile", sport, str(team_id), season_start, str(when.date()))
    if key in _cache:
        return _cache[key]
    try:
        sc = team_schedule(sport, team_id, season_start)
    except RuntimeError:
        return {}
    done = sc[sc["completed"] & (sc["date"] < when)]
    tots = _parallel(lambda gid: team_box_totals(sport, gid), done["id"])
    allowed, own, pace = [], [], []
    for t in tots:
        if isinstance(t, Exception) or str(team_id) not in t or len(t) < 2:
            continue
        me = t[str(team_id)]
        opp = next(v for k, v in t.items() if k != str(team_id))
        allowed.append(opp)
        own.append(me)
        pace.append((me["POSS"] + opp["POSS"]) / 2)
    if not allowed:
        return {}
    prof = {"n": len(allowed),
            "allowed": {k: float(np.mean([a[k] for a in allowed])) for k in _TOT_KEYS},
            "pace": float(np.mean(pace)), "allowed_pos": {}}
    for grp in ("G", "F", "C"):
        vals = [a["BYPOS"][grp] for a in allowed if a.get("BYPOS", {}).get(grp)]
        if len(vals) >= 5:
            prof["allowed_pos"][grp] = {k: float(np.mean([v[k] for v in vals])) for k in _POS_KEYS}
            prof["allowed_pos"][grp]["n"] = len(vals)
    _cache[key] = prof
    return prof


def league_avg(sport):
    with _LOCK:
        tots = list(_LEAGUE_TOT.get(sport, {}).values())
    if len(tots) < 20:
        return None
    avg = {k: float(np.mean([t[k] for t in tots])) for k in _TOT_KEYS}
    avg["POSS"] = float(np.mean([t["POSS"] for t in tots]))
    return avg


def league_avg_pos(sport, grp):
    with _LOCK:
        vals = [v for (e, t, g_), v in _LEAGUE_POS.get(sport, {}).items() if g_ == grp]
    if len(vals) < 20:
        return None
    return {k: float(np.mean([v[k] for v in vals])) for k in _POS_KEYS}


def _stat_total(d, stat):
    comp = [{"TOV": "TO"}.get(c, c) for c in BB_STATS[stat]]
    return sum(d.get(c, 0.0) for c in comp)


# ----- team context: records, streaks, rest, head-to-head, stadium

def venue_info(sport, event_id, venue_id=""):
    """Stadium details (grass/turf, altitude), looked up once per stadium and saved."""
    store = _load_store("venues.json", {})
    key = f"{sport}:{venue_id}" if venue_id else None
    if key and key in store:
        return store[key]
    info = {"name": "", "grass": None, "city": "", "state": "", "elevation_ft": None}
    try:
        summ = _get_json(f"{_espn_base(sport)}/summary", {"event": event_id}, ttl_hours=24)
        v = (summ.get("gameInfo") or {}).get("venue") or {}
        addr = v.get("address") or {}
        info.update({"name": v.get("fullName", ""), "grass": v.get("grass"),
                     "city": addr.get("city", ""), "state": addr.get("state", "")})
        venue_id = venue_id or str(v.get("id") or "")
        key = f"{sport}:{venue_id}" if venue_id else None
    except RuntimeError:
        pass
    if info["city"]:
        try:
            geo = _get_json("https://geocoding-api.open-meteo.com/v1/search",
                            {"name": info["city"], "count": 10, "countryCode": "US"}, ttl_hours=None)
            res = geo.get("results") or []
            st = str(info["state"]).lower()
            place = next((x for x in res if st and st in (str(x.get("admin1", "")).lower(),
                                                          str(x.get("admin1_code", "")).lower())), res[0] if res else None)
            if place and place.get("elevation") is not None:
                info["elevation_ft"] = round(float(place["elevation"]) * 3.281)
        except (RuntimeError, ValueError, TypeError):
            pass
    if key:
        with _LOCK:
            store = _load_store("venues.json", {})
            store[key] = info
            _save_store("venues.json", store)
    return info


def _record(won):
    w = int(np.sum(won))
    return f"{w}-{len(won) - w}"


def team_context(sport, team_id, when, opp_id=None):
    """Everything about a team's season so far that a bettor would look at."""
    ss = _season_start(when)
    try:
        sc = team_schedule(sport, team_id, ss)
    except RuntimeError:
        return {}
    done = sc[sc["completed"] & (sc["date"] < when)].dropna(subset=["pts_for", "pts_against"]).sort_values("date")
    ctx = {"games": len(done)}
    if done.empty:
        return ctx
    won = (done["pts_for"] > done["pts_against"]).values
    margin = (done["pts_for"] - done["pts_against"]).values
    home = done[done["home"] == 1]
    away = done[(done["home"] == 0) & (~done["neutral"].astype(bool))]
    streak_n = 1
    for x in won[::-1][1:]:
        if x == won[-1]:
            streak_n += 1
        else:
            break
    last10 = won[-10:]
    ctx.update({
        "record": _record(won), "win_pct": float(won.mean()),
        "home_record": _record(home["pts_for"].values > home["pts_against"].values),
        "away_record": _record(away["pts_for"].values > away["pts_against"].values),
        "home_margin": float((home["pts_for"] - home["pts_against"]).mean()) if len(home) else np.nan,
        "away_margin": float((away["pts_for"] - away["pts_against"]).mean()) if len(away) else np.nan,
        "streak": f"{'W' if won[-1] else 'L'}{streak_n}", "streak_n": streak_n * (1 if won[-1] else -1),
        "last10": _record(last10), "last10_pct": float(last10.mean()),
        "ppg": float(done["pts_for"].mean()), "opp_ppg": float(done["pts_against"].mean()),
        "margin": float(margin.mean()), "last5_margin": float(margin[-5:].mean()),
        "rest": int(min((when - done["date"].iloc[-1]).days, 14)),
        "games_last7": int((done["date"] >= when - pd.Timedelta(days=7)).sum()),
    })
    if opp_id:
        h2h = done[done["opp_id"] == str(opp_id)]
        if len(h2h):
            ctx["h2h"] = _record(h2h["pts_for"].values > h2h["pts_against"].values)
            ctx["h2h_margin"] = float((h2h["pts_for"] - h2h["pts_against"]).mean())
    if sport in OUTDOOR_SPORTS:   # how they do on grass vs turf
        surf = []
        for r in done.itertuples(index=False):
            v = venue_info(sport, r.id, r.venue_id)
            surf.append(v.get("grass"))
        done = done.assign(grass=surf)
        for label, mask in (("grass", done["grass"] == True), ("turf", done["grass"] == False)):  # noqa: E712
            part = done[mask]
            if len(part):
                ctx[f"{label}_record"] = _record(part["pts_for"].values > part["pts_against"].values)
                ctx[f"{label}_margin"] = float((part["pts_for"] - part["pts_against"]).mean())
    return ctx


def team_player_stats(sport, team_id, when):
    """Per-player minutes/points this season from box scores (basketball), and how
    many of the team's last 10 games each player played — used for injury impact and
    the teammates in/out factor. Kept for the day (every prop on a team reuses it)."""
    key = ("tps", sport, str(team_id), str(pd.Timestamp(when).date()))
    if key in _cache:
        return _cache[key]
    out = _team_player_stats(sport, team_id, when)
    if len(out):
        _cache[key] = out
    return out


def _team_player_stats(sport, team_id, when):
    ss = _season_start(when)
    try:
        sc = team_schedule(sport, team_id, ss)
    except RuntimeError:
        return pd.DataFrame()
    done = sc[sc["completed"] & (sc["date"] < when)].sort_values("date")
    rows = []
    boxes = _parallel(lambda gid: espn_box(sport, gid), done["id"])
    for i, bx in enumerate(boxes):
        if isinstance(bx, Exception):
            continue
        for r in bx.get(str(team_id), []):
            v = _bb_values(r)
            rows.append({"game": i, "name": r["name"], "played": (not r["dnp"]) and v["MIN"] > 0,
                         "MIN": v["MIN"], "PTS": v["PTS"]})
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    n_games = df["game"].max() + 1
    recent = df[df["game"] >= n_games - 10]
    played = df[df["played"]]
    out = played.groupby("name").agg(gp=("game", "count"), mpg=("MIN", "mean"), ppg=("PTS", "mean"))
    out["recent_share"] = recent[recent["played"]].groupby("name")["game"].count().reindex(out.index).fillna(0) \
        / max(1, recent["game"].nunique())
    # presence in the team's last 8 games, newer games counting more (half-life 4) — how much of the
    # team's recent results he's 'in'
    last8 = list(range(max(0, n_games - 8), n_games))
    w8 = 0.5 ** ((len(last8) - 1 - np.arange(len(last8))) / 4.0)
    played_sets = played.groupby("game")["name"].apply(set).to_dict()
    out["presence"] = [float(np.sum(w8 * np.array([nm in played_sets.get(g_, set()) for g_ in last8], float))
                             / np.sum(w8)) if len(last8) else 0.0 for nm in out.index]
    return out.reset_index()


def injury_impact(sport, team, when):
    """Rough points a team loses from players listed out/doubtful (basketball only).
    A regular who's been playing counts; someone already out for weeks is already
    in the team's recent results, so he counts little."""
    inj = _team_injuries(sport, team)
    if inj.empty:
        return 0.0, []
    outs = inj[inj["status"].str.lower().isin(["out", "doubtful"])]
    if outs.empty or sport not in ("NBA", "CBB"):
        return 0.0, [f"{r.player} ({r.pos or '?'}) {r.status}" for r in outs.itertuples()]
    ps = team_player_stats(sport, team["id"], when)
    total, notes = 0.0, []
    for r in outs.itertuples():
        hit = ps[_name_match(ps["name"], r.player)] if len(ps) else ps
        if hit is None or hit.empty:
            notes.append(f"{r.player} {r.status} (no minutes this season)")
            continue
        p = hit.iloc[0]
        if p["mpg"] < 12 or p["gp"] < 3:
            notes.append(f"{r.player} {r.status} ({p['mpg']:.0f} mpg — minor)")
            continue
        pres = float(p["presence"]) if "presence" in p else float(p["recent_share"])
        cost = INJ_PPG_SHARE * p["ppg"] * pres * (0.9 if str(r.status).lower() == "doubtful" else 1.0)
        total += cost
        notes.append(f"{r.player} {r.status} — {p['ppg']:.1f} ppg, {p['mpg']:.0f} mpg, in "
                     f"{pres:.0%} of their recent games → about -{cost:.1f} pts")
    return float(min(total, INJ_TEAM_CAP)), notes


# ----- basketball (NBA + men's college) from ESPN box scores

BB_STATS = {
    "PTS": ["PTS"], "REB": ["REB"], "AST": ["AST"], "3PM": ["3PM"],
    "STL": ["STL"], "BLK": ["BLK"], "TOV": ["TO"],
    "PRA": ["PTS", "REB", "AST"], "PR": ["PTS", "REB"],
    "PA": ["PTS", "AST"], "RA": ["REB", "AST"], "STOCKS": ["STL", "BLK"],
}


def _bb_values(r):
    v = {k: _num(r.get(k)) for k in ("MIN", "PTS", "REB", "AST", "STL", "BLK", "TO")}
    v["3PM"] = _num(str(r.get("3PT", "0-0")).split("-")[0])
    return {k: (0.0 if np.isnan(x) else x) for k, x in v.items()}


def _find_nba_team(player):
    """Search every NBA roster for the player (cached for a day)."""
    found = []
    teams_ = espn_teams("NBA")
    rosters = _parallel(lambda t: _get_json(f"{_espn_base('NBA')}/teams/{t['id']}/roster", ttl_hours=24), teams_)
    for t, data in zip(teams_, rosters):
        if isinstance(data, Exception):
            continue
        for a in data.get("athletes", []) or []:
            for p in (a.get("items", []) if "items" in a else [a]):
                found.append((t, p.get("displayName", "")))
    if not found:
        return None
    hits = _name_hits([n for _, n in found], player)
    return found[hits.index(True)][0] if any(hits) else None


def nba_player_list():
    """Every NBA player on a roster (for the search box). Cached a day."""
    names = []
    teams_ = espn_teams("NBA")
    rosters = _parallel(lambda t: _get_json(f"{_espn_base('NBA')}/teams/{t['id']}/roster", ttl_hours=24), teams_)
    for data in rosters:
        if isinstance(data, Exception):
            continue
        for a in data.get("athletes", []) or []:
            for p in (a.get("items", []) if "items" in a else [a]):
                if p.get("displayName"):
                    names.append(p["displayName"])
    return sorted(set(names))


def load_basketball(sport, player, stat, team=None, date=None):
    when = _day(date)
    start = _season_start(when)
    t = espn_team(sport, team) if team else (_find_nba_team(player) if sport == "NBA" else None)
    if t is None:
        raise ValueError(f"Couldn't find {'team ' + team if team else player + ' on any roster'}"
                         + ("" if sport == "NBA" else " — college needs team='School'."))
    if ("announced", player) not in _cache:
        _cache[("announced", player)] = True
        print(f"Loading {player}'s games ({t['name']}) from ESPN — first time takes a minute, cached after...")
    rows, lineups = [], {}
    # college rosters turn over (transfers), so last season's games are only downloaded
    # for a player with too few games this season — saves thousands of downloads
    seasons = (start - 1, start) if sport == "NBA" else (start, start - 1)
    for ss in seasons:
        if sport != "NBA" and ss != start and sum(r["SEASON"] == start for r in rows) >= CBB_MIN_GAMES_FOR_SKIP:
            continue
        try:
            sched = team_schedule(sport, t["id"], ss)
        except RuntimeError:
            continue
        sched = sched[sched["completed"] & (sched["date"].dt.normalize() < when)]
        all_boxes = _parallel(lambda gid: espn_box(sport, gid), sched["id"])
        for g, bx in zip(sched.itertuples(index=False), all_boxes):
            if isinstance(bx, Exception):
                continue
            box = bx.get(t["id"], [])
            if not box:
                continue
            lineups[g.id] = [r["name"] for r in box if not r["dnp"] and _bb_values(r)["MIN"] > 0]
            hit = _name_hits([r["name"] for r in box], player)
            if not any(hit):
                continue
            r = box[hit.index(True)]
            v = _bb_values(r)
            if r["dnp"] or v["MIN"] <= 0:
                continue
            rows.append({"GAME_DATE": g.date, "SEASON": ss, "GAME_KEY": g.id, "OPP": g.opp,
                         "OPP_ID": g.opp_id, "HOME": g.home, "USAGE": v["MIN"],
                         "TARGET": sum(v[c] for c in BB_STATS[stat]),
                         "STARTER": int(bool(r.get("starter"))), "POS": r.get("pos", "")})
    if not rows:
        raise ValueError(f"No games found for {player} with {t['name']}.")
    logs = pd.DataFrame(rows).sort_values("GAME_DATE").reset_index(drop=True)
    pairs = list(dict.fromkeys(zip(logs["OPP_ID"], logs["SEASON"])))
    vals = dict(zip(pairs, _parallel(lambda ps: _allowed(sport, ps[0], ps[1]), pairs)))
    logs["OPP_STR"] = [v if not isinstance(v := vals.get((o, s_)), Exception) else np.nan
                       for o, s_ in zip(logs["OPP_ID"], logs["SEASON"])]

    def played_keys(name):
        return {gid for gid, names in lineups.items()
                if len(names) and any(_name_hits(names, name))}

    def opp_now(opp_team, query):
        tid = opp_team["id"] if opp_team else (espn_team(sport, query) or {}).get("id")
        return _allowed(sport, tid, start)

    return {"logs": logs.drop(columns="OPP_ID"), "team": t["abbr"] or t["name"], "team_obj": t, "lineups": lineups,
            "current_season": start, "played_keys": played_keys, "opp_now": opp_now}


def load_nba(player, stat, team=None, date=None):
    return load_basketball("NBA", player, stat, team, date)


def load_cbb(player, stat, team=None, date=None):
    if not team:
        raise ValueError("College basketball needs team='School' (e.g. team='Duke').")
    return load_basketball("CBB", player, stat, team, date)


NFL_STATS = {
    "PASS_YDS": ["passing_yards"], "PASS_TD": ["passing_tds"],
    "PASS_ATT": ["attempts"], "COMP": ["completions"],
    "INT": ["passing_interceptions|interceptions"],
    "RUSH_YDS": ["rushing_yards"], "RUSH_ATT": ["carries"], "RUSH_TD": ["rushing_tds"],
    "REC": ["receptions"], "REC_YDS": ["receiving_yards"], "TARGETS": ["targets"],
    "REC_TD": ["receiving_tds"],
    "RUSH_REC_YDS": ["rushing_yards", "receiving_yards"],
    "PASS_RUSH_YDS": ["passing_yards", "rushing_yards"],
}


def _pick_col(df, spec):
    for name in spec.split("|"):
        if name in df.columns:
            return name
    raise KeyError(f"Column {spec} not in data")


def _nfl_data(seasons):
    key = ("nfl", tuple(seasons))
    if key not in _cache:
        import nflreadpy as nfl
        stats = _retry(lambda: nfl.load_player_stats(seasons, summary_level="week"))
        sched = _retry(lambda: nfl.load_schedules(seasons))
        stats = stats.to_pandas() if hasattr(stats, "to_pandas") else stats
        sched = sched.to_pandas() if hasattr(sched, "to_pandas") else sched
        _cache[key] = (stats, sched)
    return _cache[key]


def _nfl_snaps(seasons):
    """Offensive snap share by player and week (nflverse) — how much he's actually on the field."""
    key = ("nfl_snaps", tuple(seasons))
    if key not in _cache:
        try:
            import nflreadpy as nfl
            sc = _retry(lambda: nfl.load_snap_counts(seasons))
            sc = sc.to_pandas() if hasattr(sc, "to_pandas") else sc
            sc = sc[["season", "week", "team", "player", "offense_pct"]].copy()
            sc["nm"] = sc["player"].map(_norm_name)
            _cache[key] = sc
        except Exception as err:  # noqa: BLE001
            log_error("NFL snap counts", err, level="warn")
            _cache[key] = pd.DataFrame(columns=["season", "week", "team", "player", "offense_pct", "nm"])
    return _cache[key]


# EXPECTED stats (nflverse ff_opportunity): what each player SHOULD have produced from his targets,
# carries and throws, given where on the field they happened. Tested on 2023-25 weeks (predict next
# week from a recency-weighted average): mixing expected into his history beat his raw numbers for
# every stat — biggest for touchdowns (receiving TD correlation .219 → .252, passing TD .327 → .347),
# small but real for yards/catches (~1% smaller misses). Weight = the expected share that tested best.
NFL_XSTATS = {"REC_YDS": (["rec_yards_gained_exp"], 0.5), "RUSH_YDS": (["rush_yards_gained_exp"], 0.5),
              "REC": (["receptions_exp"], 0.5), "PASS_YDS": (["pass_yards_gained_exp"], 0.5),
              "COMP": (["pass_completions_exp"], 0.5), "REC_TD": (["rec_touchdown_exp"], 0.75),
              "RUSH_TD": (["rush_touchdown_exp"], 0.6), "PASS_TD": (["pass_touchdown_exp"], 0.5),
              "RUSH_REC_YDS": (["rush_yards_gained_exp", "rec_yards_gained_exp"], 0.5),
              "PASS_RUSH_YDS": (["pass_yards_gained_exp", "rush_yards_gained_exp"], 0.5)}


def _nfl_xstats(seasons):
    """Expected stats per player-week (nflverse ff_opportunity). Empty if it can't be loaded."""
    key = ("nfl_x", tuple(seasons))
    if key not in _cache:
        try:
            import nflreadpy as nfl
            x = _retry(lambda: nfl.load_ff_opportunity(seasons=list(seasons)))
            x = x.to_pandas() if hasattr(x, "to_pandas") else x
            x["season"] = pd.to_numeric(x["season"], errors="coerce")
            x["week"] = pd.to_numeric(x["week"], errors="coerce")
            _cache[key] = x
        except Exception as err:  # noqa: BLE001
            log_error("NFL expected stats", err, level="warn")
            _cache[key] = pd.DataFrame()
    return _cache[key]


def _nfl_target(df, stat):
    cols = [_pick_col(df, c) for c in NFL_STATS[stat]]
    return df[cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1)


def load_nfl(player, stat, team=None, date=None):
    start = _season_start(date)
    stats, sched = _nfl_data([start - 2, start - 1, start])
    team_col = _pick_col(stats, "team|recent_team")
    name_col = _pick_col(stats, "player_display_name|player_name")
    rows = stats[_name_match(stats[name_col], player)].copy()
    if rows.empty:
        raise ValueError(f"No NFL player named '{player}'.")
    rows = rows[rows["player_id"] == rows.sort_values(["season", "week"])["player_id"].iloc[-1]]
    rows = rows.sort_values(["season", "week"])
    position = rows["position"].iloc[-1]
    my_team = rows[team_col].iloc[-1]

    # defense vs position: what each defense allowed to this position in EARLIER weeks
    s = stats[stats["position"] == position].copy()
    s["T"] = _nfl_target(s, stat)
    wk = s.groupby(["season", "week", "opponent_team"], as_index=False)["T"].sum().sort_values(["season", "week"])
    wk["ALLOWED"] = wk.groupby(["season", "opponent_team"])["T"].transform(lambda x: x.shift(1).expanding().mean())
    rows = rows.merge(wk[["season", "week", "opponent_team", "ALLOWED"]],
                      on=["season", "week", "opponent_team"], how="left")

    sc = sched[["season", "week", "gameday", "home_team", "away_team"]]
    home = rows.merge(sc, left_on=["season", "week", team_col], right_on=["season", "week", "home_team"], how="left")
    away = rows.merge(sc, left_on=["season", "week", team_col], right_on=["season", "week", "away_team"], how="left")
    is_home = home["home_team"].notna().values
    gameday = pd.Series(np.where(is_home, home["gameday"], away["gameday"]))
    fallback = pd.to_datetime(rows["season"].astype(str) + "-09-05") + pd.to_timedelta((rows["week"] - 1) * 7, unit="D")
    dates = pd.to_datetime(gameday, errors="coerce").fillna(fallback)
    usage_cols = [c for c in ("attempts", "carries", "targets") if c in rows.columns]
    out = pd.DataFrame({
        "GAME_DATE": dates.values, "SEASON": rows["season"].values,
        "GAME_KEY": (rows["season"].astype(str) + "-" + rows["week"].astype(str)).values,
        "OPP": rows["opponent_team"].values, "HOME": is_home.astype(int),
        "USAGE": rows[usage_cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1).values,
        "TARGET": _nfl_target(rows, stat).values, "OPP_STR": rows["ALLOWED"].values,
        "SHARE": pd.to_numeric(rows["target_share"], errors="coerce").values if "target_share" in rows.columns
        else np.nan,
        "AYS": pd.to_numeric(rows["air_yards_share"], errors="coerce").values if "air_yards_share" in rows.columns
        else np.nan})
    # expected version of the stat for each of his games (mixed into his history for the projection)
    out["TARGET_X"] = np.nan
    if stat in NFL_XSTATS:
        try:
            xs = _nfl_xstats([start - 2, start - 1, start])
            cols_, wx = NFL_XSTATS[stat]
            if len(xs) and all(c in xs.columns for c in cols_):
                me_x = xs[xs["player_id"] == rows["player_id"].iloc[-1]]
                xmap = {(int(r_["season"]), int(r_["week"])): float(sum(_num(r_[c]) for c in cols_))
                        for _, r_ in me_x.iterrows()}
                xv = np.array([xmap.get((int(a), int(b)), np.nan) for a, b in zip(rows["season"], rows["week"])])
                act = out["TARGET"].to_numpy(float)
                out["TARGET_X"] = np.where(np.isfinite(xv), (1 - wx) * act + wx * xv, act)
        except Exception as err:  # noqa: BLE001
            log_error("NFL expected stats", err, level="warn")
    try:   # snap share for each of his games
        snaps = _nfl_snaps([start - 1, start])
        me = snaps[snaps["nm"] == _norm_name(rows[name_col].iloc[-1])]
        snap_map = {(int(r.season), int(r.week)): float(r.offense_pct) for r in me.itertuples(index=False)}
        out["SNAP"] = [snap_map.get((int(a), int(b))) for a, b in zip(rows["season"], rows["week"])]
        out["SNAP"] = pd.to_numeric(out["SNAP"], errors="coerce")
    except Exception:  # noqa: BLE001
        out["SNAP"] = np.nan

    def played_keys(name):
        tm = stats[_name_match(stats[name_col], name) & (stats["season"] == start) & (stats[team_col] == my_team)]
        return set(tm["season"].astype(str) + "-" + tm["week"].astype(str))

    def opp_now(opp_team, query):
        abbr = (opp_team["abbr"] if opp_team else str(query)).upper()
        canon = TO_ESPN.get(abbr, abbr)
        opp = ESPN_TO_NFLV.get(canon, canon)
        per = wk[wk["opponent_team"] == opp].groupby(["season", "week"])["T"].sum()
        this = per[per.index.get_level_values(0) == start]
        use = this if len(this) >= 3 else per.tail(8)
        return float(use.mean()) if len(use) else np.nan

    def opp_rank(opp_team, query):
        abbr = (opp_team["abbr"] if opp_team else str(query)).upper()
        canon = TO_ESPN.get(abbr, abbr)
        opp = ESPN_TO_NFLV.get(canon, canon)
        this = wk[wk["season"] == start].groupby("opponent_team")["T"].mean().sort_values(ascending=False)
        if opp not in this.index:
            return None
        return int(list(this.index).index(opp)) + 1, len(this)

    return {"logs": out, "team": my_team, "current_season": start, "opp_rank": opp_rank,
            "played_keys": played_keys, "opp_now": opp_now, "position": position,
            "player_id": rows["player_id"].iloc[-1]}


CFB_STATS = {
    "PASS_YDS": ["pass_yds"], "PASS_TD": ["pass_td"], "PASS_ATT": ["pass_att"],
    "COMP": ["comp"], "RUSH_YDS": ["rush_yds"], "RUSH_ATT": ["rush_att"],
    "RUSH_TD": ["rush_td"], "REC": ["rec"], "REC_YDS": ["rec_yds"], "REC_TD": ["rec_td"],
    "RUSH_REC_YDS": ["rush_yds", "rec_yds"], "PASS_RUSH_YDS": ["pass_yds", "rush_yds"],
}
_CFB_MAP = {("passing", "YDS"): "pass_yds", ("passing", "TD"): "pass_td",
            ("rushing", "YDS"): "rush_yds", ("rushing", "CAR"): "rush_att",
            ("rushing", "TD"): "rush_td", ("receiving", "REC"): "rec",
            ("receiving", "YDS"): "rec_yds", ("receiving", "TD"): "rec_td"}


def _cfbd(path, **params):
    key = os.environ.get("CFBD_API_KEY")
    if not key:
        raise RuntimeError("College football needs a free key from collegefootballdata.com/key — "
                           "then run: os.environ['CFBD_API_KEY'] = 'your key'")
    return _get_json(f"https://api.collegefootballdata.com{path}", params,
                     headers={"Authorization": f"Bearer {key}"}, ttl_hours=6)


def load_cfb(player, stat, team=None, date=None):
    if not team:
        raise ValueError("College football needs team='School' (e.g. team='Alabama').")
    start = _season_start(date)
    out = []
    for year in (start - 2, start - 1, start):
        for stype in ("regular", "postseason"):
            try:
                games = _cfbd("/games", year=year, team=team, seasonType=stype)
                box = _cfbd("/games/players", year=year, team=team, seasonType=stype)
            except RuntimeError as err:
                if "key" in str(err):
                    raise
                continue
            dates = {g.get("id"): g.get("startDate") or g.get("start_date") for g in games}
            for g in box:
                sides = g.get("teams", [])
                mine = [t for t in sides if (t.get("team") or t.get("school")) == team]
                other = [t for t in sides if (t.get("team") or t.get("school")) != team]
                if not mine:
                    continue
                line = {k: 0.0 for k in _CFB_MAP.values()} | {"pass_att": 0.0, "comp": 0.0}
                found = False
                for cat in mine[0].get("categories", []):
                    for typ in cat.get("types", []):
                        for a in typ.get("athletes", []):
                            if not _name_hits([a.get("name", "")], player)[0]:
                                continue
                            found = True
                            label = (cat.get("name"), typ.get("name"))
                            if label == ("passing", "C/ATT"):
                                c, _, att = str(a.get("stat", "0/0")).partition("/")
                                line["comp"], line["pass_att"] = _num(c) or 0.0, _num(att) or 0.0
                            elif label in _CFB_MAP:
                                v = _num(a.get("stat"))
                                line[_CFB_MAP[label]] = 0.0 if np.isnan(v) else v
                if found:
                    line.update({
                        "GAME_DATE": pd.to_datetime(dates.get(g.get("id")), utc=True, errors="coerce"),
                        "SEASON": year, "GAME_KEY": str(g.get("id")),
                        "OPP": (other[0].get("team") or other[0].get("school")) if other else "?",
                        "HOME": int(mine[0].get("homeAway") == "home")})
                    out.append(line)
    if not out:
        raise ValueError(f"No games found for {player} at {team}. Check both spellings.")
    df = pd.DataFrame(out)
    df["GAME_DATE"] = df["GAME_DATE"].dt.tz_convert(None)
    df["USAGE"] = df["pass_att"] + df["rush_att"] + df["rec"]
    df["TARGET"] = df[CFB_STATS[stat]].sum(axis=1)
    df["OPP_STR"] = np.nan  # filled from ESPN results in analyze()
    logs = df[["GAME_DATE", "SEASON", "GAME_KEY", "OPP", "HOME", "USAGE", "TARGET", "OPP_STR"]]
    return {"logs": logs, "team": team, "current_season": start,
            "played_keys": lambda name: None, "opp_now": None}


SPORTS = {"NBA": (BB_STATS, load_nba), "NFL": (NFL_STATS, load_nfl),
          "CFB": (CFB_STATS, load_cfb), "CBB": (BB_STATS, load_cbb)}
STATS = {sport: list(s) for sport, (s, _) in SPORTS.items()}

SCORING_STATS = {"PTS", "PRA", "PR", "PA", "3PM", "PASS_YDS", "PASS_TD", "REC_YDS", "REC",
                 "TARGETS", "REC_TD", "RUSH_TD", "RUSH_REC_YDS", "PASS_RUSH_YDS"}
PASS_GAME = {"PASS_YDS", "PASS_TD", "PASS_ATT", "COMP", "REC", "REC_YDS", "TARGETS", "REC_TD"}
RUSH_GAME = {"RUSH_YDS", "RUSH_ATT", "RUSH_TD"}
MIXED_GAME = {"RUSH_REC_YDS", "PASS_RUSH_YDS"}
QB_PASS_STATS = {"PASS_YDS", "PASS_ATT", "COMP", "PASS_TD", "PASS_RUSH_YDS"}   # the QB's own passing


# ----- health: his OWN injury. Kept outside the adjustment cap on purpose —
# a hurt player can fall well short of his normal numbers.
STATUS_CUT = {"questionable": 0.90, "game-time decision": 0.90, "day-to-day": 0.93, "probable": 0.97}
LOWER_BODY = ("knee", "ankle", "foot", "hamstring", "calf", "achilles", "quad", "groin", "hip", "thigh",
              "toe", "heel", "shin", "plantar", "adductor", "patella", "meniscus", "acl", "mcl", "leg")
HANDS_ARMS = ("wrist", "hand", "finger", "thumb", "elbow", "shoulder", "forearm")
CORE_HEAD = ("back", "rib", "oblique", "abdominal", "neck", "concussion", "head", "chest")
JUMP_STATS = {"REB", "BLK", "STOCKS", "RA", "PR", "PRA"}
SHOT_STATS = {"PTS", "3PM", "PA", "PR", "PRA"}
HEALTH_FLOOR = 0.60


MILD_WORDS = ("sore", "tight", "contusion", "bruise", "stiff", "illness", "sick", "flu", "cold", "rest",
              "maintenance", "management", "personal")
MODERATE_WORDS = ("sprain", "strain", "inflammation", "tendinitis", "tendonitis", "tendinopathy",
                  "impingement", "grade 1", "bone bruise", "spasm")
SEVERE_WORDS = ("tear", "torn", "fracture", "broken", "surgery", "grade 2", "grade 3", "dislocat",
                "stress reaction", "rupture", "concussion")


def injury_severity(text):
    """How bad it sounds, from the report's own words: (multiplier, word)."""
    t = str(text or "").lower()
    for words, mult in ((SEVERE_WORDS, 1.5), (MODERATE_WORDS, 1.0), (MILD_WORDS, 0.6)):
        hit = next((w for w in words if w in t), None)
        if hit:
            return mult, hit
    return 1.0, None


def injury_factors(sport, stat, status, text, severity=1.0):
    """How much an injury should cut THIS stat. severity scales every cut
    (0.5 = he's clearly fine, 1.5 = sounds serious). Returns [(label, factor)]."""
    st, t = str(status or "").lower(), str(text or "").lower()
    raw = []
    if st in STATUS_CUT:
        raw.append((f"listed {status} — may be limited or leave early", STATUS_CUT[st]))
    elif st and st not in ("active", "available"):
        raw.append((f"listed {status}", 0.95))
    if not raw:
        return raw
    part = next((w for w in LOWER_BODY if w in t), None)
    hand = next((w for w in HANDS_ARMS if w in t), None)
    core = next((w for w in CORE_HEAD if w in t), None)
    if sport in ("NBA", "CBB"):
        if part:
            f = 0.88 if stat in JUMP_STATS else 0.94 if stat in SHOT_STATS else 0.96
            raw.append((f"{part} injury — {'hurts jumping (boards/blocks)' if stat in JUMP_STATS else 'hurts movement'}", f))
        elif hand:
            raw.append((f"{hand} injury — hurts shooting/handling", 0.93 if stat in SHOT_STATS else 0.97))
        elif core:
            raw.append((f"{core} injury", 0.95))
    else:
        if part:
            f = 0.88 if stat in RUSH_GAME | {"REC", "REC_YDS", "TARGETS", "REC_TD", "RUSH_REC_YDS"} else 0.95
            raw.append((f"{part} injury — hurts cutting/speed", f))
        elif hand:
            f = 0.90 if stat in {"PASS_YDS", "PASS_TD", "COMP", "PASS_ATT", "PASS_RUSH_YDS"} else 0.93
            raw.append((f"{hand} injury — hurts throwing/catching", f))
        elif core:
            raw.append((f"{core} injury", 0.93))
    return [(label, float(max(0.5, 1 - (1 - f) * severity))) for label, f in raw]


# ======================================================= PLAYER MODEL =====

def _ewma(v, hl):
    """Recency-weighted average: a value `hl` places back counts half as much as the newest."""
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if not len(v):
        return np.nan
    w = 0.5 ** ((len(v) - 1 - np.arange(len(v))) / max(float(hl), 0.5))
    return float(np.sum(w * v) / np.sum(w))


def _form_mean(vals, use, seas, sport, stat=None):
    """Recent-form projection: his expected minutes (football: touches) × his production per minute.
    Both weighted toward recent games; production also weighted by minutes played, so a 6-minute
    garbage-time cameo barely moves his per-minute rate. Football passing/receiving stats use a plain
    recent-games average instead (tested better). NaN if there's nothing to go on."""
    v = np.asarray(vals, float)
    m = np.asarray(use, float)
    n = len(v)
    if n == 0:
        return np.nan
    if sport in ("NFL", "CFB") and stat not in FOOTBALL_RATE_STATS:
        return _ewma(v, FOOTBALL_EWMA)
    hm, hr = FORM_HALF_LIFE.get(sport, (4, 18))
    ok = np.isfinite(v) & np.isfinite(m) & (m > 0)
    if ok.sum() < 3:          # no usable minutes/touches → plain recent-form average
        return _ewma(v, hr / 2)
    s = np.asarray(seas)
    cur = (s == s[-1]) & ok
    mm = _ewma(m[cur] if cur.sum() >= 3 else m[ok], hm)
    w = 0.5 ** ((n - 1 - np.arange(n)) / hr)
    rate = float(np.sum((w * v)[ok]) / max(np.sum((w * m)[ok]), 1e-9))
    return float(max(mm * rate, 0.0))


def _var_fit(sport, stat):
    if sport in ("NFL", "CFB"):
        return NFL_VAR_FIT.get(stat, NFL_VAR_DEFAULT)
    return VAR_FIT.get(stat, VAR_DEFAULT)


def _form_spread(vals, use, seas, sport, stat, mean, k=25, start=8):
    """Typical swing around the projection: his own out-of-sample misses (each of his last `k`
    games predicted from only the games before it) blended with the league-wide swing for a player
    projected at `mean` — his own counts fully only once he has SPREAD_PRIOR_GAMES of them."""
    a, b = _var_fit(sport, stat)
    mu = max(float(mean), 0.05)
    league = a * mu + b * mu * mu
    v = np.asarray(vals, float)
    m = np.asarray(use, float)
    s = np.asarray(seas)
    errs = []
    for i in range(max(start, len(v) - k), len(v)):
        f = _form_mean(v[:i], m[:i], s[:i], sport, stat)
        if np.isfinite(f) and np.isfinite(v[i]):
            errs.append(v[i] - f)
    if len(errs) >= 5:
        own = float(np.mean(np.square(errs)))
        var = (len(errs) * own + SPREAD_PRIOR_GAMES * league) / (len(errs) + SPREAD_PRIOR_GAMES)
    else:
        var = league
    return float(max(np.sqrt(var), 0.5))


def build_features(logs):
    """One row per game, using only games BEFORE it."""
    df = logs.dropna(subset=["GAME_DATE"]).sort_values("GAME_DATE").reset_index(drop=True)
    df["USAGE"] = pd.to_numeric(df["USAGE"], errors="coerce").fillna(0)
    prev = df["TARGET"].shift(1)
    df["avg_last5"] = prev.rolling(5, min_periods=1).mean()
    df["avg_last10"] = prev.rolling(10, min_periods=1).mean()
    df["avg_season"] = (df.groupby("SEASON")["TARGET"].transform(lambda s: s.shift(1).expanding().mean())
                        .fillna(df["avg_last10"]))
    uprev = df["USAGE"].shift(1)
    df["usage_last5"] = uprev.rolling(5, min_periods=1).mean()
    df["usage_season"] = (df.groupby("SEASON")["USAGE"].transform(lambda s: s.shift(1).expanding().mean())
                          .fillna(df["usage_last5"]))
    # production per minute (or per touch) — separates role from efficiency
    tgt_ = df["TARGET"]
    if "TARGET_X" in df.columns and np.isfinite(pd.to_numeric(df["TARGET_X"], errors="coerce")).any():
        tgt_ = pd.to_numeric(df["TARGET_X"], errors="coerce").fillna(df["TARGET"])
    rate = (tgt_ / df["USAGE"].where(df["USAGE"] > 0)).shift(1)
    df["rate_last10"] = rate.rolling(10, min_periods=1).mean()
    df["rate_season"] = (rate.groupby(df["SEASON"]).transform(lambda s: s.expanding().mean())
                         .fillna(df["rate_last10"]))
    df["rest_days"] = df["GAME_DATE"].diff().dt.days.clip(upper=14).fillna(7)
    df["home"] = df["HOME"]
    df["opp_str"] = pd.to_numeric(df["OPP_STR"], errors="coerce")
    df["opp_str"] = df["opp_str"].fillna(df["opp_str"].mean()).fillna(0)
    return df, df.iloc[1:].reset_index(drop=True)


def _predict(train, row, parts=False, sport=None, stat=None):
    """The projection, from his games only (game factors come later in analyze):
       * recent-form projection (FORM_WEIGHT of it): expected minutes/touches × production per
         minute, both recency-weighted — the best single estimate on real games
       * the older blend for the rest: machine learning on his games, a weighted average of recent
         form, and a simple per-minute × minutes estimate
       Swing: his own out-of-sample misses blended with the league-wide swing for that projection."""
    old_mean, old_spread, old_parts = _predict_old(train, row)
    form = np.nan
    if sport and len(train) >= 3:
        try:
            tv = train["TARGET"].values
            if "TARGET_X" in train.columns and np.isfinite(pd.to_numeric(train["TARGET_X"], errors="coerce")).any():
                tv = pd.to_numeric(train["TARGET_X"], errors="coerce").fillna(train["TARGET"]).values
            form = _form_mean(tv, pd.to_numeric(train["USAGE"], errors="coerce").values,
                              train["SEASON"].values, sport, stat)
        except Exception:  # noqa: BLE001
            form = np.nan
    if np.isfinite(form):
        w = FORM_WEIGHT.get(sport, 0.75)
        mean = float(max(w * form + (1 - w) * old_mean, 0.0))
        if sport in ("NFL", "CFB"):
            mean *= FOOTBALL_LEVEL.get(stat, 1.0)
        try:
            spread = _form_spread(train["TARGET"].values, pd.to_numeric(train["USAGE"], errors="coerce").values,
                                  train["SEASON"].values, sport, stat, mean)
        except Exception:  # noqa: BLE001
            spread = old_spread
    else:
        mean, spread = old_mean, old_spread
    if parts:
        return mean, spread, dict(old_parts, form=form, old=old_mean)
    return mean, spread


_OLD_MEMO, _OLD_LOCK = {}, threading.Lock()


def _predict_old(train, row):
    """Same answer for the same player-games — re-checks (after buying odds, the pre-game check,
    another line on the same stat) skip re-fitting the machine-learning model. Speed only."""
    try:
        key = (len(train), round(float(pd.to_numeric(train["TARGET"], errors="coerce").sum()), 4),
               str(train.index[-1]) if len(train) else "",
               tuple(np.round(pd.to_numeric(row[FEATURES].iloc[0], errors="coerce").astype(float).values, 5)))
    except Exception:  # noqa: BLE001
        key = None
    if key is not None:
        with _OLD_LOCK:
            hit = _OLD_MEMO.get(key)
        if hit is not None:
            return hit[0], hit[1], dict(hit[2])
    out = _predict_old_fit(train, row)
    if key is not None:
        with _OLD_LOCK:
            if len(_OLD_MEMO) > 5000:
                _OLD_MEMO.clear()
            _OLD_MEMO[key] = (out[0], out[1], dict(out[2]))
    return out


def _predict_old_fit(train, row):
    """Three estimates, blended (the pre-2026-12-06 projection; still 25–50% of the new one):
       1. machine learning on his games (recent games weighted more)
       2. a simple weighted average of recent form
       3. his production per minute/touch × his expected minutes/touches"""
    r = row.iloc[0]
    simple = 0.5 * r["avg_last5"] + 0.3 * r["avg_last10"] + 0.2 * r["avg_season"]
    ml = np.nan
    if len(train) >= 30:
        n = len(train)
        wts = 0.5 ** ((n - 1 - np.arange(n)) / RECENCY_HALF_LIFE)
        model = GradientBoostingRegressor(n_estimators=150, max_depth=2, learning_rate=0.05,
                                          subsample=0.8, min_samples_leaf=10, random_state=7)
        model.fit(train[FEATURES], train["TARGET"], sample_weight=wts)
        ml = float(model.predict(row[FEATURES])[0])
        ml = float(np.clip(ml, 0.6 * simple, 1.5 * simple + 1))   # no wild extrapolation
        w = min(0.6, n / 150)   # more history -> trust the ML more
        base = w * ml + (1 - w) * simple
        resid = train["TARGET"] - model.predict(train[FEATURES])
        swing = float(train["TARGET"].tail(20).std()) * 0.9
        spread = max(float(resid.std()) * 1.15, swing, 0.5)
    else:
        base = simple
        spread = max(float(train["TARGET"].tail(15).std()), 0.5) if len(train) > 1 else max(simple * 0.35, 0.5)
    rate_model = np.nan
    if r.get("usage_last5", 0) > 0 and r.get("usage_season", 0) > 0 and r.get("rate_season", 0) > 0:
        rate = 0.6 * r["rate_last10"] + 0.4 * r["rate_season"]
        use = 0.6 * r["usage_last5"] + 0.4 * r["usage_season"]
        rate_model = float(rate * use)
    mean = base if np.isnan(rate_model) else 0.6 * base + 0.4 * rate_model
    spread = max(spread, 0.25 * max(mean, 0.0))   # real games never swing less than this
    mean = max(mean, 0.0)
    return mean, spread, {"ml": ml, "simple": simple, "rate": rate_model}


def sim_draws(mean, spread, n=SIMULATIONS, seed=11, stat=None):
    """Whole-number game outcomes. Low counts use a negative binomial (Poisson with
    extra spread when his games swing more than Poisson allows); bigger numbers a
    rounded normal — except lopsided stats (rushing/receiving yards, carries), which keep the
    skewed negative binomial at any size (it called the line better on real NFL games)."""
    rng = np.random.default_rng(seed)
    mean = max(mean, 0.01)
    var = max(spread, 0.01) ** 2
    if stat in SKEWED_STATS and var > mean * 1.05:
        r_ = mean ** 2 / (var - mean)
        return rng.negative_binomial(r_, r_ / (r_ + mean), n)
    if mean < 8:
        if var > mean * 1.05:
            r_ = mean ** 2 / (var - mean)
            return rng.negative_binomial(r_, r_ / (r_ + mean), n)
        return rng.poisson(mean, n)
    return np.round(np.clip(rng.normal(mean, spread, n), 0, None))


def line_probs(draws, line):
    """(over, under, push). A push only happens on whole-number lines."""
    over = float((draws > line).mean())
    push = float((draws == line).mean())
    return over, 1 - over - push, push


def simulate(mean, spread, line, n=SIMULATIONS, seed=11, stat=None):
    """Chance of OVER given the leg doesn't push (Underdog drops pushed legs)."""
    o, u, _ = line_probs(sim_draws(mean, spread, n, seed, stat=stat), line)
    return o / (o + u) if o + u > 0 else 0.5


def backtest(feats, games=25, sport=None, stat=None):
    """Walk forward: train only on earlier games, project, grade vs a stand-in line
    (his 10-game average rounded to .5, since old lines aren't free)."""
    out = []
    for i in range(max(30, len(feats) - games), len(feats)):
        train, row = feats.iloc[:i], feats.iloc[[i]]
        mean, spread = _predict(train, row, sport=sport, stat=stat)
        line = np.floor(row["avg_last10"].iloc[0] * 2) / 2 + 0.5
        mean = (1 - PROP_MARKET_WEIGHT) * mean + PROP_MARKET_WEIGHT * line
        p = _calibrate(simulate(mean, spread, line, stat=stat), stat=stat)
        actual = row["TARGET"].iloc[0]
        out.append({"correct": (actual > line) == (p >= 0.5),
                    "confident": max(p, 1 - p) >= BREAK_EVEN["2-pick power"],
                    "error": abs(actual - mean)})
    return pd.DataFrame(out)


def _with_without(data, logs, name, per_minute=False):
    """His number when a teammate sat vs played, this season.
    Returns (ratio, games without, share of his last 10 games already without him)."""
    played = data["played_keys"](name)
    if played is None:
        return None
    cur = logs[logs["SEASON"] == data["current_season"]].sort_values("GAME_DATE")
    if per_minute:   # removes noise from games he played limited minutes
        cur = cur[pd.to_numeric(cur["USAGE"], errors="coerce") > 5]
        val = cur["TARGET"] / pd.to_numeric(cur["USAGE"], errors="coerce")
    else:
        val = cur["TARGET"]
    absent = ~cur["GAME_KEY"].astype(str).isin(played)
    n_abs, n_pre = int(absent.sum()), int((~absent).sum())
    if n_abs < 3 or n_pre < 5:
        return None
    with_ = val[~absent].mean()
    if not with_ or with_ <= 0:
        return None
    ratio = float(val[absent].mean() / with_)
    if per_minute:
        # per-minute rate alone misses the bigger part: he usually PLAYS more when a teammate sits
        mins = pd.to_numeric(cur["USAGE"], errors="coerce")
        m_with, m_wo = mins[~absent].mean(), mins[absent].mean()
        if m_with and m_with > 0 and not np.isnan(m_wo):
            ratio *= float(np.clip(m_wo / m_with, 0.75, 1.35))
    recent_missed = float(absent.tail(10).mean())
    return ratio, n_abs, recent_missed


def _team_roster_names(sport, team_id):
    """Normalized names on the team's ESPN roster today (None if it can't be read)."""
    key = ("roster", sport, str(team_id), str(_day().date()))
    if key in _cache:
        return _cache[key]
    out = None
    try:
        data = _get_json(f"{_espn_base(sport)}/teams/{team_id}/roster", ttl_hours=12)
        names = set()
        for a in data.get("athletes", []) or []:
            for p_ in (a.get("items", []) if "items" in a else [a]):
                if p_.get("displayName"):
                    names.add(_norm_name(p_["displayName"]))
        out = names if len(names) >= 5 else None
    except Exception:  # noqa: BLE001
        out = None
    _cache[key] = out
    return out


def _play_chance(status):
    """Chance a listed player plays tonight, from the report's wording."""
    st = str(status or "").strip().lower()
    if not st:
        return 1.0
    for word, p in sorted(PLAY_CHANCE.items(), key=lambda kv: -len(kv[0])):
        if word in st:
            return p
    return 0.0 if "out" in st else 0.5


def _status_for(name, inj_team, teammates):
    """His status on tonight's report ('' if not listed). Exact name first; a looser 'first
    initial + last name' match only when no other teammate could be the one listed (two
    J. Williams on one roster must not swap injuries)."""
    if inj_team is None or not len(inj_team):
        return ""
    me = _norm_name(name)
    names = [_norm_name(x) for x in inj_team["player"]]
    for i, n_ in enumerate(names):
        if n_ == me:
            return str(inj_team["status"].iloc[i])
    parts = me.split()
    if not parts:
        return ""
    others = {_norm_name(t) for t in teammates} - {me}
    for i, n_ in enumerate(names):
        np_ = n_.split()
        if np_ and np_[-1] == parts[-1] and np_[0][:1] == parts[0][:1] and n_ not in others:
            clash = [o for o in others if o.split() and o.split()[-1] == parts[-1] and o.split()[0][:1] == parts[0][:1]]
            if not clash:
                return str(inj_team["status"].iloc[i])
    return ""


def lineup_factor(sport, stat, data, logs, team_info, inj_team, player, when, teammates_out=None):
    """Teammates IN and OUT tonight compared with his recent games (basketball).

    His recent numbers already reflect who was around for them. What changes tonight:
      * a regular who'd been playing is ruled out → his minutes are up for grabs (+)
      * a regular who'd been missing is back → he takes his minutes back (−)
    Each teammate counts by his minutes per game × how much of the change is new (EWMA presence in
    this player's last 8 games, half-life 4) × his chance to play from the report's wording.
    Measured on 2025-26 NBA games (see LINEUP_OUT / LINEUP_BACK). None if there's too little to go on."""
    cur = logs[logs["SEASON"] == data["current_season"]].sort_values("GAME_DATE")
    if len(cur) < 3:
        return None
    recent = cur["GAME_KEY"].astype(str).tail(8).tolist()
    w = 0.5 ** ((len(recent) - 1 - np.arange(len(recent))) / 4.0)
    ps = team_player_stats(sport, team_info["id"], when)
    if ps is None or ps.empty:
        return None
    lineups = data.get("lineups") or {}
    by_game = {str(k): {_norm_name(n_) for n_ in v} for k, v in lineups.items()}
    roster = _team_roster_names(sport, team_info["id"])
    override = [str(o).strip() for o in (teammates_out or []) if str(o).strip()]
    max_gp = float(ps["gp"].max()) if len(ps) else 0.0
    team_names = ps["name"].astype(str).tolist()
    me_n = _norm_name(player)
    me_exact = any(_norm_name(n_) == me_n for n_ in team_names)   # exact first: two J. Williams on one team
    out_min = back_min = 0.0
    out_d, back_d, ww_notes = [], [], []
    for r in ps.itertuples(index=False):
        name = str(r.name)
        is_me = _norm_name(name) == me_n if me_exact else _name_hits([name], player)[0]
        if is_me or r.mpg < LINEUP_MIN_MPG or r.gp < 3:
            continue
        nn = _norm_name(name)
        if by_game:
            pres_v = np.array([nn in by_game.get(k, set()) for k in recent], float)
        else:
            pk = data["played_keys"](name)
            if pk is None:
                return None
            pk = {str(x) for x in pk}
            pres_v = np.array([k in pk for k in recent], float)
        pres = float(np.sum(w * pres_v) / np.sum(w))
        status = _status_for(name, inj_team, team_names)
        on_roster = roster is None or nn in roster
        if override:                   # names typed in the app replace the injury report
            p_play = 0.0 if any(_name_hits(override, name)) else 1.0
            status = "out (you listed him)" if p_play == 0 else ""
        elif status:
            p_play = _play_chance(status)
        elif roster is not None and not on_roster:
            p_play = 0.0               # traded or waived since his last game with them
        else:
            p_play = 1.0
        o = float(r.mpg) * pres * (1 - p_play)
        b = 0.0
        if pres < 0.999 and p_play > 0:
            if status and _play_chance(status) > 0:      # listed but expected back (probable / questionable)
                b = float(r.mpg) * (1 - pres) * p_play
            elif (not status and roster is not None and on_roster and r.mpg >= 20 and r.gp >= 0.5 * max_gp
                  and len(pres_v) >= 5 and pres_v[-1] == 0 and (pres_v[-3:] == 0).sum() <= 2
                  and pres_v[:-2].sum() >= 3):
                # a regular who sat only his last game or two (rest, personal, a knock) and isn't on
                # tonight's report: probably back. Longer absences need the report to say he's back.
                b = float(r.mpg) * (1 - pres) * 0.6
        out_min += o
        back_min += b
        if o >= 2 and p_play <= 0.5:          # only real 'probably sits' cases are listed as out
            out_d.append(f"{name}: {status or 'gone from the roster'}, {r.mpg:.0f} min/g, "
                         f"played in {pres:.0%} of his recent games")
        if b >= 2:
            back_d.append(f"{name}: {status or 'not on the injury report'}, {r.mpg:.0f} min/g, "
                          f"missed {1 - pres:.0%} of his recent games")
        if o >= 2 and p_play <= 0.5:
            try:
                ww = _with_without(data, logs, name, per_minute=True)
            except Exception:  # noqa: BLE001
                ww = None
            if ww:
                ww_notes.append(f"{name} out: {ww[0] - 1:+.0%} per {ww[1]} games without him")
    tm = TEAM_MINUTES.get(sport, 240.0)
    raw = math.exp(LINEUP_OUT.get(stat, 0.6) * out_min / tm - LINEUP_BACK.get(stat, 0.3) * back_min / tm)
    return {"f": float(np.clip(raw, *LINEUP_CAP)), "raw": raw, "out_detail": out_d, "back_detail": back_d,
            "out_min": out_min, "back_min": back_min, "ww": ww_notes}


def _nfl_play_chance(status):
    st = str(status or "").strip().lower()
    if not st:
        return 1.0
    for word, p in sorted(NFL_PLAY_CHANCE.items(), key=lambda kv: -len(kv[0])):
        if word in st:
            return p
    return 0.0 if "out" in st or "reserve" in st else 0.75


def _on_roster(roster, name):
    """True / False when today's ESPN roster settles it (exact name, else last name + first initial),
    None when there's no roster to check."""
    if roster is None:
        return None
    nn = _norm_name(name)
    if nn in roster:
        return True
    parts = nn.split()
    if not parts:
        return True
    return any(r.split()[-1:] == parts[-1:] and r[:1] == parts[0][:1] for r in roster)


def nfl_lineup_factor(stat, data, inj_team, when, teammates_out=None, team_info=None):
    """NFL teammates IN and OUT vs his recent games: targets and carries freed up by regulars ruled out
    tonight, or taken back by regulars returning (NFL_LINEUP). None when there's too little to go on."""
    pos = str(data.get("position") or "").upper()
    key = f"{pos}:{stat}"
    if key not in NFL_LINEUP or not data.get("player_id"):
        return None
    start = data["current_season"]
    stats, _ = _nfl_data([start - 2, start - 1, start])
    tcol = _pick_col(stats, "team|recent_team")
    ncol = _pick_col(stats, "player_display_name|player_name")
    team = data["team"]
    cur = stats[(stats["season"] == start) & (stats[tcol] == team)]
    if "season_type" in cur.columns:
        cur = cur[cur["season_type"].astype(str).str.upper().isin(["REG", "POST"])]
    me = cur[cur["player_id"] == data["player_id"]].sort_values("week")
    recent = me["week"].tolist()[-4:]
    if len(recent) < 2:
        return None
    w = 0.5 ** ((len(recent) - 1 - np.arange(len(recent))) / 2.0)
    lam = 0.5 ** (1 / 4)
    override = [str(o).strip() for o in (teammates_out or []) if str(o).strip()]
    names_all = cur.drop_duplicates("player_id").set_index("player_id")[ncol].astype(str).to_dict()
    team_names = list(names_all.values())
    roster = _team_roster_names("NFL", team_info["id"]) if team_info and team_info.get("id") else None
    sums = {"vt": 0.0, "rt": 0.0, "vc": 0.0, "rc": 0.0}
    out_d, back_d = [], []
    for pid, g in cur[cur["player_id"] != data["player_id"]].groupby("player_id"):
        g = g.sort_values("week")
        tg_v = pd.to_numeric(g["targets"], errors="coerce").fillna(0).to_numpy(float) if "targets" in g else np.zeros(len(g))
        ca_v = pd.to_numeric(g["carries"], errors="coerce").fillna(0).to_numpy(float) if "carries" in g else np.zeros(len(g))
        wts = lam ** (len(g) - 1 - np.arange(len(g)))
        tg, ca = float(np.sum(wts * tg_v) / np.sum(wts)), float(np.sum(wts * ca_v) / np.sum(wts))
        if tg < 3 and ca < 5:
            continue
        weeks = set(g["week"])
        pres_v = np.array([wk in weeks for wk in recent], float)
        pres = float(np.sum(w * pres_v) / np.sum(w))
        name = names_all.get(pid, "")
        if override:                      # names typed in the app replace the injury report
            p_play = 0.0 if any(_name_hits(override, name)) else 1.0
            status = "out (you listed him)" if p_play == 0 else ""
        else:
            status = _status_for(name, inj_team, team_names)
            p_play = _nfl_play_chance(status)
            # traded or cut: gone from today's roster AND missed his last game (the second check keeps a
            # name spelled differently on ESPN from wiping out a healthy starter)
            if not status and pres_v[-1] == 0 and _on_roster(roster, name) is False:
                p_play, status = 0.0, "no longer on the roster"
        o_t, o_c = tg * pres * (1 - p_play), ca * pres * (1 - p_play)
        b_t = b_c = 0.0
        if pres < 0.999 and p_play > 0:
            if status:
                b_t, b_c = tg * (1 - pres) * p_play, ca * (1 - pres) * p_play
            elif len(pres_v) >= 3 and pres_v[-1] == 0 and pres_v[:-1].sum() >= 2:
                b_t, b_c = tg * (1 - pres) * 0.6, ca * (1 - pres) * 0.6   # sat one game, not listed: probably back
        sums["vt"] += o_t
        sums["vc"] += o_c
        sums["rt"] += b_t
        sums["rc"] += b_c
        if (o_t + o_c) >= 1.5 and p_play <= 0.5:
            out_d.append(f"{name}: {status or 'out'}, {tg:.1f} targets / {ca:.1f} carries a game, "
                         f"played {pres:.0%} of his recent games")
        if (b_t + b_c) >= 1.5:
            back_d.append(f"{name}: {status or 'not on the injury report'}, {tg:.1f} targets / {ca:.1f} carries "
                          f"a game, missed {1 - pres:.0%} of his recent games")
    bvt, brt, bvc, brc = NFL_LINEUP[key]
    raw = math.exp(bvt * sums["vt"] / NFL_TEAM_TARGETS + brt * sums["rt"] / NFL_TEAM_TARGETS
                   + bvc * sums["vc"] / NFL_TEAM_CARRIES + brc * sums["rc"] / NFL_TEAM_CARRIES)
    return {"f": float(np.clip(raw, *NFL_LINEUP_CAP)), "raw": raw, "out_detail": out_d, "back_detail": back_d,
            "out_min": sums["vt"] + sums["vc"], "back_min": sums["rt"] + sums["rc"], "ww": [],
            "unit": "targets + carries a game", "cap": NFL_LINEUP_CAP}


def analyze(sport, player, stat, line, opponent=None, home=None, team=None, game_date=None,
            teammates_out=None, show_backtest=True, quiet=False):
    """
    sport:          "NBA", "NFL", "CFB" or "CBB"
    player:         full name, e.g. "Ty Jerome"
    stat:           see STATS (e.g. PTS, REB, PRA, PASS_YDS, REC_YDS, RUSH_REC_YDS)
    line:           the Underdog line, e.g. 24.5
    opponent/home:  optional — found automatically from the schedule when possible
    team:           college only, the player's school ("Alabama", "Duke")
    game_date:      "2026-12-01" (default today)
    teammates_out:  ["Name", ...] to override the injury report
    """
    fresh_memory()
    sport, stat = sport.upper(), stat.upper()
    if sport not in SPORTS:
        raise ValueError(f"Sport must be one of {list(SPORTS)}")
    stats_map, loader = SPORTS[sport]
    if stat not in stats_map:
        raise ValueError(f"{sport} stats: {list(stats_map)}")
    when = _day(game_date)
    say = (lambda *a, **k: None) if quiet else print

    data = loader(player, stat, team=team, date=when)
    logs = data["logs"].copy()
    logs = logs[pd.to_datetime(logs["GAME_DATE"]).dt.normalize() < when]   # only games before this one
    my_team = team or data["team"]

    # --- find the game: opponent, home/away, odds, venue
    g, side, notes = None, None, []
    try:
        g, side = find_game(sport, when, my_team, opponent)
    except RuntimeError as err:
        notes.append(f"schedule lookup failed ({err})")
    if g is not None:
        other = "away" if side == "home" else "home"
        if opponent is None:
            opponent = g[other]["abbr"] or g[other]["name"]
        if home is None:
            home = side == "home" and not g["neutral"]
    if opponent is None or home is None:
        raise ValueError("Couldn't find his game on that date — pass opponent= and home=.")

    # --- opponent strength
    other_team = g[other] if g is not None else None
    if data["opp_now"] is not None:
        opp_now = data["opp_now"](other_team, opponent)
    else:   # college football: opponent's points allowed, from ESPN
        logs["OPP_STR"] = [_allowed_by_name(sport, o, s) for o, s in zip(logs["OPP"], logs["SEASON"])]
        tid = other_team["id"] if other_team else (espn_team(sport, opponent) or {}).get("id")
        opp_now = _allowed(sport, tid, data["current_season"]) if tid else np.nan

    hist, feats = build_features(logs)
    if len(hist) < 3:
        raise ValueError("Fewer than 3 games on record — not enough to say anything.")
    if np.isnan(opp_now):
        opp_now = float(feats["opp_str"].mean()) if len(feats) else 0.0
    cs = hist[hist["SEASON"] == hist["SEASON"].iloc[-1]]
    cur_vals = cs["TARGET"]
    # barely used lately? (see NO_ROLE_GAMES) — he played, so it's not a DNP, but the zeros say nothing
    # about tonight if his role is changing
    no_role = ""
    last_n = hist.tail(NO_ROLE_GAMES)
    if len(last_n) >= 3:
        u_last = float(pd.to_numeric(last_n["USAGE"], errors="coerce").fillna(0).mean())
        if sport in ("NFL", "CFB"):
            zeros = bool((pd.to_numeric(last_n["TARGET"], errors="coerce").fillna(0) == 0).all())
            if u_last < NO_ROLE_TOUCHES or (zeros and stat not in ZERO_OK_STATS and u_last < NO_ROLE_ZERO_TOUCHES):
                snap_ = pd.to_numeric(last_n["SNAP"], errors="coerce") if "SNAP" in last_n.columns else pd.Series(dtype=float)
                snap_txt = ""
                if snap_.notna().any():
                    snap_txt = (" — special teams only, no offensive snaps" if snap_.fillna(0).max() < 0.02 else
                                f" — on the field for {snap_.mean():.0%} of the offense's snaps")
                no_role = (f"barely used lately: {u_last:.1f} touches a game over his last {len(last_n)} games"
                           + (f", 0 {stat} in every one" if zeros else "") + snap_txt)
        elif u_last < NO_ROLE_MINUTES:
            no_role = f"barely playing lately: {u_last:.1f} minutes a game over his last {len(last_n)} games"
    up = {"avg_last5": hist["TARGET"].tail(5).mean(), "avg_last10": hist["TARGET"].tail(10).mean(),
          "avg_season": cur_vals.mean(), "usage_last5": hist["USAGE"].tail(5).mean(),
          "usage_season": cs["USAGE"].mean(),
          "rest_days": min((when - hist["GAME_DATE"].iloc[-1]).days, 14),
          "home": int(home), "opp_str": opp_now}
    rate_all = (hist["TARGET"] / hist["USAGE"].where(hist["USAGE"] > 0))
    up["rate_last10"] = rate_all.tail(10).mean()
    up["rate_season"] = (cs["TARGET"] / cs["USAGE"].where(cs["USAGE"] > 0)).mean()
    upcoming = pd.DataFrame([up])
    base_mean, spread, parts = _predict(feats, upcoming, parts=True, sport=sport, stat=stat)
    new_proj_ok = bool(np.isfinite(parts.get("form", np.nan)))

    # ------------------------------------------------------------ context
    team_info = g[side] if g is not None else None
    inj_team = _team_injuries(sport, team_info) if team_info else pd.DataFrame(
        columns=["player", "status", "detail", "body", "date", "pos"])
    me = inj_team[_name_match(inj_team["player"], player)] if len(inj_team) else inj_team
    status = me["status"].iloc[0] if len(me) else ""
    inj_text = (str(me["detail"].iloc[0]) + " " + str(me["body"].iloc[0])) if len(me) else ""
    inj_date = pd.to_datetime(me["date"].iloc[0], errors="coerce") if len(me) else pd.NaT
    returning = str(status).lower() in ("questionable", "probable", "day-to-day", "game-time decision", "available")

    # has his team played without him lately? (his log only shows games he played)
    missed, last_played = 0, pd.Timestamp(hist["GAME_DATE"].iloc[-1]).normalize()
    spotty = 0          # games he sat out of his team's last SPOTTY_GAMES[1] (not just in a row)
    if team_info:
        try:
            sc_ = team_schedule(sport, team_info["id"], _season_start(when))
            lag = pd.Timedelta(days=3 if sport in ("NFL", "CFB") else 0)   # football stats post late
            done_ = sc_[sc_["completed"] & (sc_["date"].dt.normalize() < when - lag)]
            missed = int((done_["date"].dt.normalize() > last_played).sum())
            if sport in ("NBA", "CBB") and "GAME_KEY" in hist.columns:      # match by ESPN game id
                played_ids = set(hist["GAME_KEY"].astype(str))
                last_k = done_.sort_values("date")["id"].astype(str).tail(SPOTTY_GAMES[1])
                spotty = int(sum(1 for i_ in last_k if i_ not in played_ids))
        except Exception:  # noqa: BLE001
            missed = 0

    # ------------------------------------------------- game adjustments (capped)
    adj = []
    outs = list(teammates_out) if teammates_out else (
        inj_team[inj_team["status"].str.lower().isin(["out", "doubtful"])]["player"].tolist() if len(inj_team) else [])
    outs = [o for o in outs if not _name_hits([o], player)[0]]
    tm_detail, tm_f, back_detail, lineup = [], 1.0, [], None
    if sport in ("NBA", "CBB") and team_info:
        # basketball: who's in and who's out vs his recent games (measured on real games, see LINEUP_OUT)
        try:
            lineup = lineup_factor(sport, stat, data, logs, team_info, inj_team, player, when, teammates_out)
        except Exception as err:  # noqa: BLE001
            log_error("teammates in/out", err, level="warn")
            lineup = None
    elif sport == "NFL":
        # football: targets / carries freed up or taken back vs his recent games (NFL_LINEUP)
        try:
            lineup = nfl_lineup_factor(stat, data, inj_team, when, teammates_out, team_info=team_info)
        except Exception as err:  # noqa: BLE001
            log_error("NFL teammates in/out", err, level="warn")
            lineup = None
    if lineup is not None:
        tm_f, tm_detail, back_detail = lineup["f"], lineup["out_detail"], lineup["back_detail"]
    for name in ([] if lineup is not None else outs[:6]):
        try:
            ww = _with_without(data, logs, name, per_minute=sport in ("NBA", "CBB"))
        except Exception:  # noqa: BLE001
            ww = None
        if not ww:
            continue
        ratio, n, recent_missed = ww
        weight = n / (n + 10) * (1 - recent_missed)
        f = 1 + (ratio - 1) * weight
        tm_f *= f
        tm_detail.append(f"{name}: {ratio - 1:+.0%} in {n} g without, out for "
                         f"{recent_missed:.0%} of his last 10 → counts {f - 1:+.1%}")
    college_tm = 1.0
    if tm_detail and lineup is None:
        college_tm = float(np.clip(tm_f, *TEAMMATE_CAP))   # applied after the combined cap, like NBA/NFL
        if abs(college_tm - 1) < 0.005:
            college_tm = 1.0

    # NFL usage trend: is he on the field more/less lately, and getting more/less of the targets
    # and deep looks? (snap share, target share, air-yards share — last 3 games vs his season)
    usage_note = []
    if sport == "NFL":
        use_parts = []
        for col, label, stats_for in (("SNAP", "snap share", None),
                                      ("SHARE", "target share", ("REC", "REC_YDS", "RUSH_REC_YDS", "TARGETS")),
                                      ("AYS", "air-yards share", ("REC_YDS", "RUSH_REC_YDS"))):
            if col not in cs.columns or (stats_for and stat not in stats_for):
                continue
            v = pd.to_numeric(cs[col], errors="coerce").dropna()
            if len(v) >= 4 and v.mean() > 0.02:
                r3 = float(v.tail(3).mean() / v.mean())
                use_parts.append(r3)
                usage_note.append(f"{label} last 3: {v.tail(3).mean():.0%} vs season {v.mean():.0%}")
        if use_parts:
            f = float(np.clip(1 + (np.mean(use_parts) - 1) * 0.5, 0.9, 1.1))
            # strength by position, measured on top of the new projection (USAGE_TREND_K)
            pos_ = str(data.get("position") or "").upper()
            f = float(f ** USAGE_TREND_K.get(pos_, 0.3)) if new_proj_ok else f
            if abs(f - 1) >= 0.01:
                adj.append(("usage trend (" + "; ".join(usage_note) + ")", f))

    if sport == "NBA" and g is not None and stat in ("PTS", "PRA", "PR", "PA") and when >= _day():
        lean_, ref_note = crew_lean(g)
        if lean_:
            f = float(np.clip(1 + lean_ / 225 * 0.8, 0.98, 1.02))
            if abs(f - 1) >= 0.003:
                adj.append((ref_note.replace("Refs:", "refs:"), f))

    team_spread = np.nan
    if g is not None and not np.isnan(g["home_spread"]):
        team_spread = g["home_spread"] if side == "home" else -g["home_spread"]
    has_vegas = g is not None and not np.isnan(g["total_line"]) and not np.isnan(team_spread)
    implied = avg_pts = np.nan
    if has_vegas:
        implied = g["total_line"] / 2 - team_spread / 2
        avg_pts = _scored(sport, team_info["id"], _season_start(when))
        if not np.isnan(avg_pts) and avg_pts > 0:
            if sport in ("NFL", "CFB"):
                k = FOOTBALL_VEGAS_K.get(stat, 0.0)
            else:
                k = 0.5 if stat in ("PTS", "3PM") else 0.3 if stat in SCORING_STATS else 0.0
            if k:
                f = float(np.clip((implied / avg_pts) ** k, 0.80, 1.22))   # k is measured; clip only stops junk
                if abs(f - 1) >= 0.002 or sport not in ("NFL", "CFB"):
                    adj.append((f"Vegas: team implied {implied:.1f} vs avg {avg_pts:.1f}", f))

    # matchup: what this opponent allows in THIS stat (basketball: from box scores)
    match_info = {}
    my_pos = ""
    if "POS" in hist.columns:
        pos_recent = hist["POS"].astype(str).tail(10)
        pos_recent = pos_recent[pos_recent != ""]
        if len(pos_recent):
            my_pos = pos_group(pos_recent.mode().iloc[0])
    if sport in ("NBA", "CBB") and other_team is not None:
        try:
            ss_ = _season_start(when)
            prof_op = team_profile(sport, other_team["id"], ss_, when)
            prof_me = team_profile(sport, team_info["id"], ss_, when)
            lg = league_avg(sport)
            if prof_op and lg:
                # the whole team's defense in this stat (tested better than 'allows X to his position')
                allowed_ = _stat_total(prof_op["allowed"], stat)
                league_ = _stat_total(lg, stat)
                n_ = prof_op["n"]
                who = ""
                if league_ > 0:
                    raw_ = allowed_ / league_
                    # how much of it to believe, per stat (measured on 2025-26 games); the Vegas team
                    # total already carries part of the defense for scoring stats
                    vegas_on = any(l_.startswith("Vegas") for l_, _ in adj)
                    k = MATCHUP_K.get(stat, 0.6) * (MATCHUP_VEGAS_SHARE
                                                    if (stat in SCORING_STATS and vegas_on) else 1.0)
                    shrink = n_ / (n_ + 8)
                    f = float(np.clip(1 + (raw_ ** k - 1) * shrink, *MATCHUP_CAP))
                    match_info = {"allowed": allowed_, "league": league_, "raw": raw_, "n": n_, "who": who}
                    if abs(f - 1) >= 0.005:
                        adj.append((f"matchup: {opponent} allows {allowed_:.1f} {stat}{who}/game vs league {league_:.1f}", f))
                if prof_me and lg.get("POSS"):
                    exp_pace = (prof_me["pace"] + prof_op["pace"]) / 2
                    match_info["pace"] = exp_pace / lg["POSS"]
                    if stat not in SCORING_STATS or stat in ("REB", "AST"):
                        f = float(np.clip(1 + (match_info["pace"] - 1) * 0.5, 0.95, 1.05))
                        if abs(f - 1) >= 0.005:
                            adj.append((f"pace: {'fast' if f > 1 else 'slow'} game expected "
                                        f"({match_info['pace']:.0%} of league pace)", f))
        except Exception:  # noqa: BLE001
            pass
    elif sport == "NFL" and feats["opp_str"].mean() > 0 and opp_now > 0:
        raw_ = opp_now / float(feats["opp_str"].mean())
        f = float(np.clip(raw_ ** NFL_MATCHUP_K, 0.92, 1.08))
        if abs(f - 1) >= 0.005:
            adj.append((f"matchup: defense allows {opp_now:.1f} to his position (his usual {feats['opp_str'].mean():.1f})", f))
    elif sport == "CFB" and feats["opp_str"].mean() > 0 and opp_now > 0:
        f = float(np.clip((opp_now / float(feats["opp_str"].mean())) ** 0.3, 0.94, 1.06))
        if abs(f - 1) >= 0.005:
            adj.append((f"matchup: {opponent} allows {opp_now:.1f} pts (his usual opponents {feats['opp_str'].mean():.1f})", f))

    if sport in ("NBA", "CBB") and not np.isnan(team_spread):
        big, huge = (11, 15) if sport == "NBA" else (15, 20)
        if up["usage_last5"] >= 28 and abs(team_spread) >= big:
            adj.append((f"blowout risk (spread {team_spread:+.1f}), starter sits late",
                        0.93 if abs(team_spread) >= huge else 0.96))

    wx = None
    if sport == "NFL":
        if not np.isnan(team_spread) and stat in SCRIPT_PER_7:
            # measured on 2025-26: favorites throw less and run more, smoothly with the spread
            f = float(np.exp(SCRIPT_PER_7[stat] * np.clip(-team_spread, -17, 17) / 7))
            if abs(f - 1) >= 0.005:
                fav = team_spread < 0
                adj.append((f"game script ({'favored' if fav else 'underdog'} by {abs(team_spread):.1f})", f))
        wx = football_weather(g)
        wf = weather_factors(wx)
        f = wf["pass"] if stat in PASS_GAME else wf["rush"] if stat in RUSH_GAME else \
            (wf["pass"] + wf["rush"]) / 2 if stat in MIXED_GAME else 1.0
        if stat in QB_PASS_STATS:
            f *= wf["qb"]
        pos_w = str(data.get("position") or "").upper()
        if stat in RUSH_GAME and pos_w and pos_w not in ("RB", "FB", "HB"):
            # measured 2012-25: the weather boost is a RUNNING BACK effect. QB rushing goes DOWN in the cold
            # (−11% per 10°F below 35) and receivers' rushing doesn't move — so no boost for them.
            f = 1.0
        if wf["notes"] and f != 1.0:
            adj.append(("weather: " + ", ".join(wf["notes"]), f))
        if wf["bad"] and stat in RUSH_GAME and (not pos_w or pos_w in ("RB", "FB", "HB")):
            # bad weather pulls the Vegas total DOWN, which used to drag rushing down with it — backwards:
            # teams run MORE in it. Keep the total's pull on rushing only when it's pushing up.
            adj[:] = [(l_, max(f_, 1.0) if l_.startswith("Vegas") else f_) for l_, f_ in adj]
    elif sport in OUTDOOR_SPORTS:
        if not np.isnan(team_spread) and abs(team_spread) >= 7:
            fav = team_spread < 0
            gs = {"pass": 0.97 if fav else 1.05, "rush": 1.05 if fav else 0.94}
            f = gs["pass"] if stat in PASS_GAME else gs["rush"] if stat in RUSH_GAME else \
                (gs["pass"] + gs["rush"]) / 2 if stat in MIXED_GAME else 1.0
            if f != 1.0:
                adj.append((f"game script ({'favored' if fav else 'underdog'} by {abs(team_spread):.1f})", f))
        wx = football_weather(g)
        wf = weather_factors(wx)
        f = wf["pass"] if stat in PASS_GAME else wf["rush"] if stat in RUSH_GAME else \
            (wf["pass"] + wf["rush"]) / 2 if stat in MIXED_GAME else 1.0
        if stat in QB_PASS_STATS:
            f *= wf["qb"]
        pos_w = str(data.get("position") or "").upper()
        if stat in RUSH_GAME and pos_w and pos_w not in ("RB", "FB", "HB"):
            # measured 2012-25: the weather boost is a RUNNING BACK effect. QB rushing goes DOWN in the cold
            # (−11% per 10°F below 35) and receivers' rushing doesn't move — so no boost for them.
            f = 1.0
        if wf["notes"] and f != 1.0:
            adj.append(("weather: " + ", ".join(wf["notes"]), f))
        if wf["bad"] and stat in RUSH_GAME and (not pos_w or pos_w in ("RB", "FB", "HB")):
            # bad weather pulls the Vegas total DOWN, which used to drag rushing down with it — backwards:
            # teams run MORE in it. Keep the total's pull on rushing only when it's pushing up.
            adj[:] = [(l_, max(f_, 1.0) if l_.startswith("Vegas") else f_) for l_, f_ in adj]

    raw_f = float(np.prod([f for _, f in adj])) if adj else 1.0
    lo, hi = learned_cap(sport)
    total_f = float(np.clip(raw_f, lo, hi))

    # ------------------------------------------------- health (NOT capped)
    sev, sev_word = injury_severity(inj_text)
    sev_notes = []
    if sev_word:
        sev_notes.append(f"report says '{sev_word}' → {'mild' if sev < 1 else 'serious' if sev > 1 else 'moderate'}")
    if status and not pd.isna(inj_date):
        since = cs[cs["GAME_DATE"] >= inj_date.normalize()]
        before = cs[cs["GAME_DATE"] < inj_date.normalize()]
        days_on = (when - inj_date.normalize()).days
        if len(since) >= 2 and len(before) >= 3 and before["TARGET"].mean() > 0:
            perf = since["TARGET"].mean() / before["TARGET"].mean()
            perf = 1 + (perf - 1) * len(since) / (len(since) + 3)
            if perf >= 0.95:
                sev *= 0.5
                sev_notes.append(f"has played {len(since)} games since it was reported at {perf:.0%} of normal → "
                                 "probably fine")
            elif perf < 0.85:
                sev *= 1.25
                sev_notes.append(f"only {perf:.0%} of normal in {len(since)} games since → clearly limited")
        elif days_on <= 3 and len(since) == 0:
            sev *= 1.15
            sev_notes.append(f"fresh injury (reported {days_on} day(s) ago), no games since")
    health = injury_factors(sport, stat, status, inj_text, sev)
    u_cs = pd.to_numeric(cs["USAGE"], errors="coerce")
    last2 = u_cs.tail(2).mean()
    if (status or missed >= 1) and len(u_cs) >= 6 and u_cs.mean() > 0 and last2 / u_cs.mean() < 0.85:
        drop = last2 / u_cs.mean()
        health.append((f"{'minutes' if sport in ('NBA', 'CBB') else 'touches'} down {1 - drop:.0%} in his last 2 "
                       "games — looks limited", float(max(0.75, 1 - (1 - drop) * 0.6))))
    if missed >= 1 and (returning or missed == 1):
        f = 0.95 if missed == 1 else 0.92 if missed <= 3 else 0.88
        health.append((f"first game back after missing {missed} — minutes may be eased in", f))
    elif spotty >= 2 and missed == 0:
        health.append((f"in and out of the lineup: sat {spotty} of his team's last {SPOTTY_GAMES[1]} games — "
                       "minutes aren't steady", 0.95 if spotty == 2 else 0.9))
    health_f = float(max(HEALTH_FLOOR, np.prod([f for _, f in health]))) if health else 1.0
    risky = str(status).lower() in STATUS_CUT and str(status).lower() != "probable"

    # ------------------------------------------------- role change (not capped)
    role = []
    if "STARTER" in cs.columns and len(cs) >= 6 and cs["TARGET"].mean() > 0:
        st_ = pd.to_numeric(cs["STARTER"], errors="coerce").fillna(0).astype(int)
        starts, bench = cs[st_ == 1], cs[st_ == 0]
        last2, share = int(st_.tail(2).sum()), float(st_.mean())
        base_avg = cs["TARGET"].mean()
        if last2 == 2 and share < 0.5 and len(starts) >= 2 and len(bench) >= 3:
            ratio = starts["TARGET"].mean() / base_avg
            f = float(np.clip(1 + (ratio - 1) * len(starts) / (len(starts) + 4), 0.8, 1.3))
            if abs(f - 1) >= 0.01:
                role.append((f"now starting (last 2 games) — he averages {starts['TARGET'].mean():.1f} as a starter "
                             f"vs {base_avg:.1f} overall", f))
        elif last2 == 0 and share > 0.5 and len(bench) >= 2 and len(starts) >= 3:
            ratio = bench["TARGET"].mean() / base_avg
            f = float(np.clip(1 + (ratio - 1) * len(bench) / (len(bench) + 4), 0.75, 1.2))
            if abs(f - 1) >= 0.01:
                role.append((f"moved to the bench (last 2 games) — he averages {bench['TARGET'].mean():.1f} off the "
                             f"bench vs {base_avg:.1f} overall", f))
    new_proj = np.isfinite(parts.get("form", np.nan))
    # the recent-minutes projection already sees a new role (tested on 2025-26: no gain from also
    # multiplying), so a role change is shown as a reason and only multiplies on the old projection
    role_f = (float(np.prod([f for _, f in role])) if role else 1.0) if not new_proj else 1.0
    lineup_f = float(tm_f) if lineup is not None else college_tm     # teammates in/out (own cap)

    # ------------------------------------------------- final number + odds
    model_mean = base_mean * total_f * health_f * role_f * lineup_f
    mean = (1 - PROP_MARKET_WEIGHT) * model_mean + PROP_MARKET_WEIGHT * line
    try:
        bias_adj, bias_note = stat_bias(sport, stat, line)     # fix stats the model keeps missing
    except Exception:  # noqa: BLE001
        bias_adj, bias_note = 0.0, ""
    mean = max(mean + bias_adj, 0.0)
    # the swing grows slower than the projection (real games: miss² ≈ a·proj + b·proj²), so a 15% bump
    # in his number widens his range ~7%, not 15%
    a_v, b_v = _var_fit(sport, stat)
    mu_v = max(base_mean, 0.05)
    e_v = 0.5 * (a_v + 2 * b_v * mu_v) / (a_v + b_v * mu_v) if new_proj else 1.0
    spread = spread * (total_f * health_f * role_f * lineup_f) ** e_v * (1.15 if risky else 1.0)
    draws = sim_draws(mean, spread, stat=stat)
    o_, u_, push = line_probs(draws, line)
    p_raw = o_ / (o_ + u_) if o_ + u_ > 0 else 0.5
    try:
        lean, lean_note = side_lean(sport)                     # learned over/under tendency
    except Exception:  # noqa: BLE001
        lean, lean_note = 0.0, ""
    p_over = float(np.clip(_calibrate(p_raw, stat=stat) + lean, 0.01, 0.99))
    model_p_over = p_over
    # outside markets: sportsbooks (odds already bought) and PrizePicks' line
    try:
        mkt = market_view(sport, player, stat, line, spread,
                          team_name=(g[side]["name"] if g is not None else my_team), game_date=when)
    except Exception:  # noqa: BLE001
        mkt = None
    if mkt:
        p_over = (1 - mkt["w"]) * p_over + mkt["w"] * mkt["p_over"]
    side_pick, prob = ("OVER", p_over) if p_over >= 0.5 else ("UNDER", 1 - p_over)

    def p_over_at(L):    # the same recipe at any line (for line shopping)
        o2, u2, _ = line_probs(draws, L)
        po = float(np.clip(_calibrate(o2 / (o2 + u2) if o2 + u2 > 0 else 0.5, stat=stat) + lean, 0.01, 0.99))
        if mkt:
            po = (1 - mkt["w"]) * po + mkt["w"] * float(1 - norm.cdf((L - mkt["mu"]) / max(spread, 0.5)))
        return po
    shop, middle_p = None, None
    if mkt and mkt.get("pp_line") is not None and abs(mkt["pp_line"] - line) > 1e-9:
        L2 = float(mkt["pp_line"])
        p2 = p_over_at(L2)
        p2_side = p2 if side_pick == "OVER" else 1 - p2
        if p2_side > prob + 0.005:
            shop = {"site": "PrizePicks", "line": L2, "prob": p2_side}
        lo_, hi_ = sorted([line, L2])
        middle_p = float(((draws > lo_) & (draws < hi_)).mean())
    raw_prob = p_raw if side_pick == "OVER" else 1 - p_raw
    ladder = []
    for d in (-2, -1, 0, 1, 2):
        L = line + d
        if L < 0:
            continue
        o2, u2, _ = line_probs(draws, L)
        po = _calibrate(o2 / (o2 + u2), stat=stat) if o2 + u2 > 0 else 0.5
        po = float(np.clip(po + lean, 0.01, 0.99))
        if mkt:
            po = (1 - mkt["w"]) * po + mkt["w"] * float(1 - norm.cdf((L - mkt["mu"]) / max(spread, 0.5)))
        ladder.append((L, po))

    # ------------------------------------------------- the reasoning
    recent = hist["TARGET"].tail(10)
    vs = hist[hist["OPP"].astype(str).str.upper() == str(opponent).upper()]["TARGET"]
    reasons, factor_keys = [], []

    def why(tag, text, key=None):
        reasons.append((tag, text))
        if key and tag in ("OVER", "UNDER"):
            factor_keys.append((key, tag))

    def ou(x, margin=0.0):
        return "OVER" if x > line + margin else "UNDER" if x < line - margin else "•"
    unit = "min" if sport in ("NBA", "CBB") else "touches/targets"
    l5 = hist["TARGET"].tail(5).mean()
    why(ou(l5), f"Last 5 games: avg {l5:.1f} vs line {line}", "form")
    why(ou(cur_vals.mean()), f"Season: avg {cur_vals.mean():.1f} over {len(cur_vals)} games", "season")
    hits = int((recent > line).sum())
    why("OVER" if hits >= 0.6 * len(recent) else "UNDER" if hits <= 0.4 * len(recent) else "•",
        f"Went over {line} in {hits} of his last {len(recent)}", "hitrate")
    u5, us = hist["USAGE"].tail(5).mean(), cs["USAGE"].mean()
    if us > 0 and abs(u5 / us - 1) >= 0.08:
        why("OVER" if u5 > us else "UNDER", f"Role {'growing' if u5 > us else 'shrinking'}: {unit} last 5 "
                                            f"{u5:.1f} vs season {us:.1f}", "role")
    if "SHARE" in hist.columns:
        sh = pd.to_numeric(cs["SHARE"], errors="coerce").dropna()
        if len(sh) >= 4 and sh.mean() > 0 and abs(sh.tail(3).mean() / sh.mean() - 1) >= 0.1:
            why("OVER" if sh.tail(3).mean() > sh.mean() else "UNDER",
                f"Target share last 3: {sh.tail(3).mean():.0%} vs season {sh.mean():.0%}", "role")
    hv, av = cs[cs["HOME"] == 1]["TARGET"], cs[cs["HOME"] == 0]["TARGET"]
    if len(hv) >= 3 and len(av) >= 3:
        this = hv.mean() if home else av.mean()
        why(ou(this), f"{'Home' if home else 'Road'} games this season: avg {this:.1f} "
                      f"(home {hv.mean():.1f} / road {av.mean():.1f})", "homeaway")
    if match_info.get("league"):
        r_ = match_info["raw"]
        why("OVER" if r_ > 1.03 else "UNDER" if r_ < 0.97 else "•",
            f"Matchup: {opponent} allows {match_info['allowed']:.1f} {stat}{match_info.get('who', '')} per game vs league "
            f"{match_info['league']:.1f} ({r_ - 1:+.0%}, {match_info['n']} games)", "matchup")
        if match_info.get("pace"):
            pc = match_info["pace"]
            why("OVER" if pc > 1.02 else "UNDER" if pc < 0.98 else "•",
                f"Pace: this game projects at {pc:.0%} of league pace ({'more' if pc >= 1 else 'fewer'} chances)", "pace")
    else:
        usual = float(feats["opp_str"].mean()) if len(feats) else np.nan
        if not np.isnan(opp_now) and usual and not np.isnan(usual):
            rank = None
            try:
                if "opp_rank" in data:
                    rank = data["opp_rank"](other_team, opponent)
                elif other_team:
                    rank = allowed_rank(sport, other_team["id"], data["current_season"])
            except Exception:  # noqa: BLE001
                rank = None
            what = f"{stat} to {data.get('position', 'his position')}s" if sport == "NFL" else "points"
            rk = (f" — {rank[0]}{'st' if rank[0] == 1 else 'nd' if rank[0] == 2 else 'rd' if rank[0] == 3 else 'th'}"
                  f" most generous of {rank[1]}") if rank else ""
            tag = "OVER" if opp_now > usual * 1.03 else "UNDER" if opp_now < usual * 0.97 else "•"
            why(tag, f"Matchup: {opponent} allows {opp_now:.1f} {what} per game{rk} "
                     f"(his opponents usually allow {usual:.1f})", "matchup")
    if len(vs):
        why(ou(vs.mean()) if len(vs) >= 2 else "•",
            f"vs {opponent} before: avg {vs.mean():.1f} in {len(vs)} game(s), over the line {(vs > line).sum()}x", "h2h")
    rest_now = int(up["rest_days"])
    if sport in ("NBA", "CBB") and rest_now <= 1:
        why("•", "Back-to-back: players who suit up on the 2nd night play about normally (2025-26 data) — "
                 "the risk is him resting, so check he's active", "rest")
    else:
        why("•", f"Rest: {rest_now} day(s) since his last game")
    ctx_me = ctx_op = {}
    if g is not None:
        ctx_me = team_context(sport, team_info["id"], when, other_team["id"])
        ctx_op = team_context(sport, other_team["id"], when, team_info["id"])
        if ctx_me.get("games"):
            why("•", f"His team: {ctx_me['record']} (last 10 {ctx_me['last10']}, streak {ctx_me['streak']}), "
                     f"scoring {ctx_me['ppg']:.1f} a game")
        if ctx_op.get("games"):
            trend = ""
            if ctx_op["games"] >= 6:
                l5_allowed = ctx_op["opp_ppg"] + (ctx_op["margin"] - ctx_op["last5_margin"])
                trend = f"; allowing about {l5_allowed:.1f} lately"
            why("•", f"Opponent: {ctx_op['record']} (road {ctx_op['away_record']}, home {ctx_op['home_record']}), "
                     f"allows {ctx_op['opp_ppg']:.1f} a game{trend}")
            if sport in ("NBA", "CBB") and ctx_op["rest"] <= 1:
                why("OVER", f"{opponent} is on a back-to-back — tired defense", "opp_rest")
        opp_inj = _team_injuries(sport, other_team)
        opp_out = opp_inj[opp_inj["status"].str.lower().isin(["out", "doubtful"])] if len(opp_inj) else opp_inj
        if len(opp_out):
            why("OVER" if len(opp_out) >= 2 else "•",
                f"{opponent} missing: " + ", ".join(f"{r.player}{' (' + r.pos + ')' if r.pos else ''}"
                                                    for r in opp_out.head(5).itertuples()), "opp_injuries")
    if lineup is not None:
        if tm_detail or back_detail:
            parts_ = ([f"OUT — {'; '.join(tm_detail)}"] if tm_detail else []) + \
                     ([f"BACK — {'; '.join(back_detail)}"] if back_detail else [])
            why("OVER" if lineup_f > 1.005 else "UNDER" if lineup_f < 0.995 else "•",
                f"Teammates in/out vs his recent games → ×{lineup_f:.2f}: " + " · ".join(parts_), "lineup")
        for w_ in lineup.get("ww", []):
            why("•", f"With/without this season: {w_}")
    elif tm_detail:
        why("OVER" if tm_f > 1 else "UNDER", "Teammates out: " + "; ".join(tm_detail), "teammates")
    for label, f in adj:
        if label.startswith("Vegas"):
            why("OVER" if f > 1.005 else "UNDER" if f < 0.995 else "•",
                label + " (how many points Vegas expects his team to score)", "vegas")
        elif label.startswith("blowout"):
            why("UNDER", label.capitalize(), "blowout")
        elif label.startswith("game script"):
            why("OVER" if f > 1 else "UNDER", label.capitalize(), "script")
    if sport in OUTDOOR_SPORTS and g is not None:
        if wx:
            why("UNDER" if any(f < 1 for l_, f in adj if l_.startswith("weather")) else "•",
                f"Weather: {wx['temp']:.0f}°F, wind {wx['wind']:.0f} mph, precip chance {wx['precip_prob']:.0f}%",
                "weather")
        else:
            why("•", "Weather: indoors / roof" if g.get("indoor") else "Weather: no forecast yet")
        v = venue_info(sport, g["id"], g.get("venue_id", ""))
        if v.get("grass") is not None:
            why("•", f"Field: {'grass' if v['grass'] else 'turf'} at {v.get('name') or g.get('venue') or 'the stadium'}"
                     " (turf plays a bit faster; small effect)")
    if g is not None and sport in ("NBA",) and not home:
        v = venue_info(sport, g["id"], g.get("venue_id", ""))
        if v.get("elevation_ft") and v["elevation_ft"] >= 4000:
            why("UNDER", f"Road game at altitude ({v['elevation_ft']:,} ft) — visitors tend to tire", "altitude")
    for label, f in health:
        why("UNDER", f"⚠️ Health: {label} (×{f:.2f})", "health")
    for label, f in role:
        if new_proj:
            why("•", f"Role change: {label} — already in his recent-minutes projection")
        else:
            why("OVER" if f > 1 else "UNDER", f"Role change: {label} (×{f:.2f})", "starter")
    for n_ in sev_notes:
        why("•", f"Injury read: {n_}")
    if missed >= 1:
        why("•", f"⚠️ Hasn't played in his team's last {missed} game(s) (last played {last_played.date()}) — "
                 "his numbers are from before that")
    if no_role:
        why("•", f"⚠️ No recent role — {no_role}. He played, so it isn't a DNP, but a line on him usually means "
                 "his role is changing")
    why(ou(mean, abs(line) * 0.02), f"Model projection {mean:.1f} vs line {line}", "model")
    if bias_note:
        why("OVER" if bias_adj > 0 else "UNDER", bias_note[0].upper() + bias_note[1:], "selfcorrect")
    if abs(lean) >= 0.005:
        why("OVER" if lean > 0 else "UNDER", f"Over/under tendency: {lean_note} → leans {'OVER' if lean > 0 else 'UNDER'} "
                                             f"by {abs(lean) * 100:.1f} pts", "side")
    timing, stale = None, []
    if when.normalize() >= _day().normalize():
        try:
            timing = line_timing(sport, player, stat, line, when)
        except Exception:  # noqa: BLE001
            timing = None
    if timing:
        if timing["new"]:
            why("•", f"🆕 Fresh line — Underdog posted it at {timing['first_seen']}. New lines are the softest "
                     "before money moves them.")
        if abs(timing["line_now"] - timing["first_line"]) > 1e-9:
            up_ = timing["line_now"] > timing["first_line"]
            why("OVER" if up_ else "UNDER", f"Underdog moved this line {timing['first_line']:g} → {timing['line_now']:g} "
                                            f"since {timing['first_seen']} — money/news has been on the "
                                            f"{'OVER' if up_ else 'UNDER'}", "move")
        elif g is not None:
            stale = news_since_line(sport, g[side]["name"], timing["first_seen"], when)
            if stale:
                why("•", f"⚡ {', '.join(stale)} ruled out today and Underdog hasn't moved this line since "
                         f"{timing['first_seen']} — possible stale line (the projection already counts it)")
    if mkt:
        tag = "OVER" if mkt["p_over"] >= 0.53 else "UNDER" if mkt["p_over"] <= 0.47 else "•"
        if mkt["n_books"]:
            bl = "/".join(f"{x:g}" for x in mkt["book_lines"][:3])
            why(tag, f"Sportsbooks ({mkt['source']}, vig removed): {mkt['p_over']:.0%} OVER at {line:g} "
                     f"— their line {bl}" + (f", PrizePicks {mkt['pp_line']:g}" if mkt["pp_line"] is not None else ""),
                "market")
        else:
            why(tag, f"PrizePicks has {mkt['pp_line']:g} (Underdog {line:g}) → about {mkt['p_over']:.0%} OVER here",
                "market")
    sanity = ""
    ref = [x for x in (cur_vals.mean(), recent.mean()) if x and not np.isnan(x)]
    if ref and not health and all(abs(model_mean / r_ - 1) > 0.35 for r_ in ref):
        sanity = (f"Projection {model_mean:.1f} is far from his averages ({', '.join(f'{r_:.1f}' for r_ in ref)}) "
                  "with no injury to explain it — double-check before betting.")
        why("•", "⚠️ " + sanity)
    line_jump = ""
    if sport in LINE_JUMP and side_pick == "UNDER":
        mult_j, add_j, n_j = LINE_JUMP[sport]
        rec_j = float(pd.to_numeric(hist["TARGET"].tail(n_j), errors="coerce").mean())
        if stat in add_j and not np.isnan(rec_j) and line >= max(rec_j * mult_j, rec_j + add_j[stat]):
            line_jump = (f"the line ({line:g}) is way above his last {n_j} games ({rec_j:.1f} a game) — books set it "
                         "there for a reason (bigger role, teammate out)")
            why("OVER", "⚠️ Line jump: " + line_jump + ". An UNDER here bets against news the model may not see.",
                "linejump")
    n_over = sum(1 for t, _ in reasons if t == "OVER")
    n_under = sum(1 for t, _ in reasons if t == "UNDER")

    # ------------------------------------------------- verdict
    if status.lower() in ("out", "doubtful"):
        verdict = "SKIP — he's listed out/doubtful."
    elif missed >= INACTIVE_GAMES and not returning:
        verdict = (f"SKIP — he's missed his team's last {missed} games (last played {last_played.date()}) and "
                   "isn't on the injury report. Check he's active before betting.")
    elif spotty >= SPOTTY_GAMES[0] and str(status).lower() not in ("available", "active"):
        verdict = (f"SKIP — he's sat out {spotty} of his team's last {SPOTTY_GAMES[1]} games (rest or injury "
                   "management), so he may not play or may be on a minutes limit. Check he's active first.")
    elif no_role:
        ahead = f" ({tm_detail[0].split(':')[0]} is out tonight, so his role may grow)" if tm_detail else ""
        verdict = (f"SKIP — {no_role}{ahead}. A line on a player with no recent role usually means it's changing "
                   "(someone ahead of him hurt, or a promotion). The model only sees the zeros, so it sits this out.")
    elif prob >= BREAK_EVEN["2-pick power"] + 0.03:
        verdict = f"LEAN {side_pick}. Model sees value."
    elif prob >= BREAK_EVEN["2-pick power"]:
        verdict = f"Thin lean {side_pick}. Barely clears break-even."
    else:
        verdict = "PASS. Not enough edge to beat the payout."
    clash = bool(mkt and mkt["n_books"] and abs(model_p_over - mkt["p_over"]) >= 0.25)
    if clash and not verdict.startswith("SKIP"):
        verdict = ("PASS — the model and the sportsbooks disagree sharply. That usually means news the "
                   "model can't see (injury, minutes, role). Only play it if you know why.")
    skip = verdict.startswith("SKIP")
    skip_why = ("" if not skip else f"listed {status}" if status.lower() in ("out", "doubtful") else
                f"hasn't played his team's last {missed} games" if missed >= INACTIVE_GAMES and not returning else
                f"sat out {spotty} of his team's last {SPOTTY_GAMES[1]} games" if verdict.startswith("SKIP — he's sat out")
                else f"no recent role ({no_role.split(':')[0]})")

    bt_summary = None
    if show_backtest and len(feats) > 35:
        bt = backtest(feats, sport=sport, stat=stat)
        conf = bt[bt["confident"]]
        bt_summary = {"n": len(bt), "right": float(bt["correct"].mean()),
                      "conf_right": float(conf["correct"].mean()) if len(conf) else None,
                      "conf_n": len(conf), "miss": float(bt["error"].mean())}

    # ------------------------------------------------- text report
    say(f"\n[{sport}] {player} — {stat} {line}   ({'vs' if home else '@'} {opponent})")
    say("-" * 64)
    if status:
        say(f"⚠️  Injury report: {status.upper()} — {me['detail'].iloc[0][:70]}")
    if missed >= 1:
        say(f"⚠️  Hasn't played in his team's last {missed} game(s) — last played {last_played.date()}"
            + ("" if status else " (not on the injury report — could be rest, suspension or a demotion)"))
    if no_role:
        say(f"⚠️  No recent role — {no_role}")
    say(f"Season avg {cur_vals.mean():.1f} ({len(cur_vals)} g)   last 5: {l5:.1f}"
        f"   last 10: {recent.mean():.1f}   over {line} in {hits} of last {len(recent)}")
    if len(vs):
        say(f"vs {opponent}: avg {vs.mean():.1f} in {len(vs)} games, over the line {(vs > line).sum()}x")
    say(f"Rest days: {rest_now}" + ("  (back-to-back)" if sport in ("NBA", "CBB") and rest_now <= 1 else ""))
    if wx:
        say(f"Kickoff weather: {wx['temp']:.0f}°F, wind {wx['wind']:.0f} mph, precip chance {wx['precip_prob']:.0f}%")
    unit_ = "minute" if sport in ("NBA", "CBB") else "touch"
    old_bits = [f"ML {parts['ml']:.1f}" if not np.isnan(parts.get("ml", np.nan)) else "",
                f"averages {parts['simple']:.1f}",
                f"per-{unit_} × usage {parts['rate']:.1f}" if not np.isnan(parts.get("rate", np.nan)) else ""]
    old_txt = " · ".join(b_ for b_ in old_bits if b_)
    if np.isfinite(parts.get("form", np.nan)):
        say(f"\nModel projection:      {base_mean:.1f}   (recent {unit_}s × per-{unit_} form "
            f"{parts['form']:.1f}, {FORM_WEIGHT.get(sport, 0.75):.0%} · older blend {parts['old']:.1f}: {old_txt})")
    else:
        say(f"\nModel projection:      {base_mean:.1f}   ({old_txt})")
    for label, f in adj:
        say(f"  × {f:.3f}  {label}")
        if label.startswith("teammates out"):
            for d in tm_detail:
                say(f"           {d}")
    if total_f != raw_f:
        say(f"  (these together were ×{raw_f:.3f}; capped at ×{total_f:.3f} — the cap adjusts itself as props are graded)")
    if lineup is not None and (tm_detail or back_detail):
        cap_l = lineup.get("cap", LINEUP_CAP)
        say(f"  Teammates in/out (own cap {cap_l[0]:g}–{cap_l[1]:g}):")
        unit_l = lineup.get("unit", "min")
        say(f"  × {lineup_f:.3f}  {lineup['out_min']:.1f} {unit_l} of regulars out, {lineup['back_min']:.1f} back "
            "(vs his recent games)")
        for d in tm_detail:
            say(f"           out: {d}")
        for d in back_detail:
            say(f"           back: {d}")
    if lineup is None and tm_detail and lineup_f != 1.0:
        say(f"  × {lineup_f:.3f}  teammates out (own cap {TEAMMATE_CAP[0]:g}–{TEAMMATE_CAP[1]:g}):")
        for d in tm_detail:
            say(f"           {d}")
    if role and not new_proj:
        say("  Role change (not capped):")
        for label, f in role:
            say(f"  × {f:.3f}  {label}")
    if health:
        say("  Health (not capped):")
        for label, f in health:
            say(f"  × {f:.3f}  {label}")
        for n_ in sev_notes:
            say(f"           {n_}")
        if risky:
            say("           range widened 15% — he could leave early")
    say(f"After adjustments:     {model_mean:.1f}")
    say(f"Blended with the line: {mean:.1f}   ({PROP_MARKET_WEIGHT:.0%} toward {line} — the line knows things too)")
    say(f"Typical swing:         ±{spread:.1f}")
    if not quiet:
        _print_reasons(reasons, f"WHY  ({n_over} point OVER, {n_under} point UNDER)")
    say(f"\nSimulated {SIMULATIONS:,} games →  OVER {p_over:.0%}   UNDER {1 - p_over:.0%}   (calibrated"
        + (f"; {push:.0%} push chance on a whole-number line" if push > 0.005 else "") + ")")
    say("Nearby lines:  " + "   ".join(f"{L:g}: O {po:.0%}" for L, po in ladder))
    say("Underdog break-even per leg:")
    for name, need in BREAK_EVEN.items():
        say(f"  {name:13s} {need:.1%}  {'✅' if prob >= need else '❌'}")
    say(f"\n→ {verdict}")
    if sanity:
        say(f"⚠️ {sanity}")
    for n_ in notes:
        say(f"(note: {n_})")
    if bt_summary and not quiet:
        say(f"\nBacktest on his last {bt_summary['n']} games (stand-in lines):")
        say(f"  All calls right:        {bt_summary['right']:.0%}")
        if bt_summary["conf_right"] is not None:
            say(f"  Confident calls right:  {bt_summary['conf_right']:.0%}  ({bt_summary['conf_n']} picks)")
        say(f"  Average miss:           {bt_summary['miss']:.1f}")
    elif show_backtest and not quiet:
        say("\n(Not enough games for a backtest yet.)")

    recent_games = [{"date": str(pd.Timestamp(r_.GAME_DATE).date()), "opp": str(r_.OPP), "home": int(r_.HOME),
                     "value": float(r_.TARGET), "usage": float(r_.USAGE)}
                    for r_ in hist.tail(10).itertuples(index=False)]
    return {"sport": sport, "player": player, "stat": stat, "line": line, "pick": side_pick,
            "prob": prob, "projection": mean, "model_projection": model_mean, "base": base_mean,
            "parts": parts, "spread": spread, "game_id": g["id"] if g else None,
            "status": status, "inj_text": inj_text.strip(), "verdict": verdict, "skip": skip,
            "skip_why": skip_why, "no_role": no_role, "line_jump": line_jump,
            "raw_prob": raw_prob, "missed": missed, "spotty": spotty, "last_played": str(last_played.date()),
            "game_date": str(when.date()), "opponent": str(opponent), "home": bool(home), "team": team or "",
            "my_team": str(my_team), "reasons": reasons, "factors": factor_keys,
            "n_over": n_over, "n_under": n_under,
            "agree": (n_over if side_pick == "OVER" else n_under),
            "against": (n_under if side_pick == "OVER" else n_over),
            "adj": adj, "raw_adj": raw_f, "total_adj": total_f, "health": health, "sev_notes": sev_notes,
            "role": role, "pos": my_pos,
            "series": {str(pd.Timestamp(d_).date()): float(v_) for d_, v_ in zip(hist["GAME_DATE"], hist["TARGET"])},
            "market": mkt, "model_p_over": model_p_over, "clash": clash,
            "cat_off": category_off(sport, stat, side_pick),
            "shop": shop, "middle_p": middle_p, "timing": timing, "stale": stale, "lean": lean,
            "bias_adj": bias_adj,
            "team_name": (g[side]["name"] if g is not None else str(my_team)),
            "game_start": (str(g["date"]) if g is not None else ""),
            "steady": steady_score({"recent_games": recent_games}),
            "risky": risky, "push": push, "ladder": ladder, "sanity": sanity, "backtest": bt_summary,
            "season_avg": float(cur_vals.mean()), "l5": float(l5), "l10": float(recent.mean()),
            "hits": hits, "n_recent": len(recent), "recent_games": recent_games, "rest": rest_now,
            "weather": wx, "ctx_me": ctx_me, "ctx_op": ctx_op, "tm_detail": tm_detail,
            "back_detail": back_detail, "lineup_f": lineup_f,
            "lineup": ({k_: v_ for k_, v_ in lineup.items() if k_ in ("out_min", "back_min", "raw", "unit")}
                       if lineup is not None else None),
            "new_proj": bool(new_proj), "role_applied": bool(role) and not new_proj,
            "nfl_pos": str(data.get("position") or "") if sport in ("NFL", "CFB") else ""}


# ===================================================== ENTRY BUILDER =====

def _hit_distribution(probs):
    dist = np.zeros(len(probs) + 1)
    dist[0] = 1.0
    for p in probs:
        dist[1:] = dist[1:] * (1 - p) + dist[:-1] * p
        dist[0] *= (1 - p)
    return dist


def _entry_kelly(dist, n, kind, boost=1.0):
    """Fraction of bankroll a full-Kelly bettor would stake. We use a quarter of it."""
    if kind == "power":
        P = POWER_PAYOUTS[n] * boost
        q = dist[n]
        return max(0.0, (q * P - 1) / (P - 1)) if P > 1 else 0.0
    pays = {k: v * boost for k, v in FLEX_PAYOUTS[n].items()}
    ev = sum(dist[k] * v for k, v in pays.items()) - 1
    var = sum(dist[k] * (pays.get(k, 0) - 1 - ev) ** 2 for k in range(n + 1))
    return max(0.0, ev / var) if var > 0 else 0.0


def suggest_stake(kelly_frac):
    """Quarter-Kelly, capped at your max % of bankroll. Returns (dollars, pct) or None."""
    st = get_settings()
    bank = bankroll_now()
    if bank <= 0:
        return None
    pct = min(kelly_frac / 4, st["max_stake_pct"] / 100)
    return round(bank * pct, 2), pct


# ----- linked picks: legs from the same game don't hit independently. Measured (2026-12-06) as how
# two players' SURPRISES (actual − projection) move together in the same game: NBA 2025-26 starters
# (~20,000–60,000 pairs per stat pair), college hoops 2025-26, NFL 2023-26. Teammates' points barely
# move together in the NBA (+0.02 — the old −0.08 guess was wrong), assists feed teammates' points
# (+0.11), opponents' points +0.06; NFL QB yards ↔ his receivers' yards +0.33, opposing running backs
# −0.15 (one team runs the clock, the other throws). Two particular players' own history did NOT
# predict their future link any better than these averages (tested), so only the averages are used.
_SCORE_STATS = {"PTS", "PRA", "PR", "PA", "3PM"}
_PASS_STATS = {"PASS_YDS", "PASS_TD", "COMP", "PASS_ATT", "PASS_RUSH_YDS"}
_REC_STATS = {"REC", "REC_YDS", "TARGETS", "REC_TD", "RUSH_REC_YDS"}
_PAIR_CORR_TXT = {
    "NBA": """
    opp AST PA +0.042 | opp AST PR +0.036 | opp AST PRA +0.038 | opp AST PTS +0.040
    opp AST TOV +0.021 | opp PA PA +0.074 | opp PA PR +0.063 | opp PA PRA +0.069
    opp PA PTS +0.067 | opp PA RA +0.034 | opp PA TOV +0.037 | opp PR PR +0.058
    opp PR PRA +0.063 | opp PR PTS +0.057 | opp PR RA +0.038 | opp PR REB +0.023
    opp PR TOV +0.034 | opp PRA PRA +0.067 | opp PRA PTS +0.063 | opp PRA RA +0.038
    opp PRA REB +0.022 | opp PRA TOV +0.037 | opp PTS PTS +0.061 | opp PTS RA +0.033
    opp PTS TOV +0.034 | opp RA RA +0.027 | opp RA REB +0.028 | opp RA TOV +0.021
    opp REB REB +0.039 | opp REB STOCKS +0.023 | opp STOCKS TOV +0.079 | opp TOV TOV +0.030
    team 3PM AST +0.073 | team 3PM RA +0.049 | team AST PA +0.101 | team AST PR +0.100
    team AST PRA +0.093 | team AST PTS +0.109 | team PA PA +0.076 | team PA PR +0.062
    team PA PRA +0.082 | team PA PTS +0.051 | team PA RA +0.096 | team PA REB +0.050
    team PA STOCKS +0.036 | team PA TOV +0.027 | team PR PR +0.049 | team PR PRA +0.070
    team PR PTS +0.036 | team PR RA +0.095 | team PR REB +0.050 | team PR STOCKS +0.036
    team PR TOV +0.035 | team PRA PRA +0.087 | team PRA PTS +0.060 | team PRA RA +0.091
    team PRA REB +0.050 | team PRA STOCKS +0.038 | team PRA TOV +0.035 | team PTS PTS +0.022
    team PTS RA +0.100 | team PTS REB +0.050 | team PTS STOCKS +0.033 | team PTS TOV +0.026
    team RA RA +0.024 | team RA REB +0.021 | team RA STOCKS +0.026 | team RA TOV +0.031
    team REB STOCKS +0.022 | team REB TOV +0.035 | team TOV TOV +0.036""",
    "CBB": """
    opp PA PA +0.043 | opp PA PR +0.030 | opp PA PRA +0.032 | opp PA PTS +0.041
    opp PR PR +0.026 | opp PR PRA +0.026 | opp PR PTS +0.031 | opp PRA PRA +0.027
    opp PRA PTS +0.032 | opp PTS PTS +0.040 | opp REB REB +0.026 | team 3PM AST +0.094
    team 3PM PR -0.036 | team 3PM PTS -0.040 | team 3PM RA +0.051 | team AST PA +0.071
    team AST PR +0.063 | team AST PRA +0.064 | team AST PTS +0.070 | team PA PTS -0.023
    team PA RA +0.048 | team PR PR -0.029 | team PR PTS -0.037 | team PR RA +0.042
    team PRA RA +0.043 | team PTS PTS -0.046 | team PTS RA +0.046""",
    "NFL": """
    opp QB:COMP QB:PASS_TD +0.116 | opp QB:COMP QB:PASS_YDS +0.060 | opp QB:COMP QB:RUSH_YDS +0.027
    opp QB:COMP RB:REC -0.047 | opp QB:COMP RB:RUSH_REC_YDS +0.026 | opp QB:COMP RB:RUSH_YDS +0.030
    opp QB:COMP WR:REC_YDS +0.038 | opp QB:PASS_ATT QB:PASS_TD +0.105 | opp QB:PASS_ATT QB:PASS_YDS +0.051
    opp QB:PASS_ATT QB:RUSH_YDS +0.033 | opp QB:PASS_ATT RB:REC -0.059 | opp QB:PASS_ATT RB:RUSH_ATT +0.045
    opp QB:PASS_ATT RB:RUSH_REC_YDS +0.067 | opp QB:PASS_ATT RB:RUSH_YDS +0.073 | opp QB:PASS_ATT WR:REC_YDS +0.035
    opp QB:PASS_TD QB:PASS_TD +0.127 | opp QB:PASS_TD QB:PASS_YDS +0.139 | opp QB:PASS_TD QB:RUSH_YDS +0.040
    opp QB:PASS_TD RB:REC +0.032 | opp QB:PASS_TD RB:RUSH_ATT -0.021 | opp QB:PASS_TD RB:RUSH_REC_YDS +0.041
    opp QB:PASS_TD RB:RUSH_YDS +0.031 | opp QB:PASS_TD WR:REC +0.068 | opp QB:PASS_TD WR:REC_YDS +0.077
    opp QB:PASS_YDS QB:PASS_YDS +0.122 | opp QB:PASS_YDS QB:RUSH_YDS +0.049 | opp QB:PASS_YDS RB:RUSH_ATT -0.029
    opp QB:PASS_YDS RB:RUSH_REC_YDS +0.032 | opp QB:PASS_YDS RB:RUSH_YDS +0.027 | opp QB:PASS_YDS WR:REC_YDS +0.055
    opp QB:RUSH_YDS QB:RUSH_YDS +0.059 | opp QB:RUSH_YDS RB:RUSH_ATT -0.022 | opp QB:RUSH_YDS WR:REC_YDS +0.029
    opp RB:REC RB:REC -0.040 | opp RB:REC WR:REC -0.033 | opp RB:RUSH_ATT RB:RUSH_ATT -0.172
    opp RB:RUSH_ATT RB:RUSH_REC_YDS -0.146 | opp RB:RUSH_ATT RB:RUSH_YDS -0.162 | opp RB:RUSH_REC_YDS RB:RUSH_REC_YDS -0.121
    opp RB:RUSH_REC_YDS RB:RUSH_YDS -0.137 | opp RB:RUSH_YDS RB:RUSH_YDS -0.149 | opp WR:REC WR:REC_YDS +0.026
    opp WR:REC_YDS WR:REC_YDS +0.031 | team QB:COMP RB:REC +0.275 | team QB:COMP RB:RUSH_ATT -0.080
    team QB:COMP RB:RUSH_YDS -0.113 | team QB:COMP WR:REC +0.299 | team QB:COMP WR:REC_YDS +0.218
    team QB:PASS_ATT RB:REC +0.225 | team QB:PASS_ATT RB:RUSH_ATT -0.100 | team QB:PASS_ATT RB:RUSH_REC_YDS -0.042
    team QB:PASS_ATT RB:RUSH_YDS -0.130 | team QB:PASS_ATT WR:REC +0.245 | team QB:PASS_ATT WR:REC_YDS +0.186
    team QB:PASS_TD RB:REC +0.026 | team QB:PASS_TD RB:RUSH_REC_YDS +0.069 | team QB:PASS_TD RB:RUSH_YDS +0.029
    team QB:PASS_TD WR:REC +0.099 | team QB:PASS_TD WR:REC_YDS +0.149 | team QB:PASS_YDS RB:REC +0.180
    team QB:PASS_YDS RB:RUSH_ATT -0.021 | team QB:PASS_YDS RB:RUSH_REC_YDS +0.053 | team QB:PASS_YDS RB:RUSH_YDS -0.063
    team QB:PASS_YDS WR:REC +0.260 | team QB:PASS_YDS WR:REC_YDS +0.327 | team QB:RUSH_YDS RB:REC +0.068
    team QB:RUSH_YDS RB:RUSH_ATT +0.026 | team QB:RUSH_YDS RB:RUSH_REC_YDS +0.027 | team RB:REC RB:REC +0.065
    team RB:REC RB:RUSH_ATT -0.172 | team RB:REC RB:RUSH_REC_YDS -0.106 | team RB:REC RB:RUSH_YDS -0.143
    team RB:REC WR:REC +0.038 | team RB:RUSH_ATT RB:RUSH_ATT -0.092 | team RB:RUSH_ATT RB:RUSH_REC_YDS -0.027
    team RB:RUSH_ATT WR:REC -0.025 | team RB:RUSH_REC_YDS WR:REC -0.028 | team RB:RUSH_YDS RB:RUSH_YDS +0.053
    team RB:RUSH_YDS WR:REC -0.039 | team WR:REC WR:REC +0.044""",
}


def _parse_pair_corr(txt):
    out = {}
    for chunk in txt.replace("\n", "|").split("|"):
        f_ = chunk.split()
        if len(f_) == 4:
            out[(f_[0], *sorted([f_[1], f_[2]]))] = float(f_[3])
    return out


PAIR_CORR = {k: _parse_pair_corr(v) for k, v in _PAIR_CORR_TXT.items()}
PAIR_CORR["CFB"] = PAIR_CORR["NFL"]
# a player's surprise vs the game's total surprise, and vs his own team's spread surprise
TOTAL_CORR = {
    "NBA": {"PTS": 0.18, "REB": -0.05, "AST": 0.14, "3PM": 0.12, "PRA": 0.17, "PR": 0.15, "PA": 0.21,
            "RA": 0.05, "STOCKS": -0.02, "TOV": -0.04},
    "CBB": {"PTS": 0.23, "REB": -0.04, "AST": 0.14, "3PM": 0.13, "PRA": 0.21, "PR": 0.19, "PA": 0.25,
            "RA": 0.05, "STOCKS": -0.02, "TOV": -0.02},
    "NFL": {"QB:PASS_YDS": 0.30, "QB:PASS_TD": 0.47, "QB:COMP": 0.16, "QB:PASS_ATT": 0.10, "QB:RUSH_YDS": 0.05,
            "WR:REC": 0.13, "WR:REC_YDS": 0.19, "RB:RUSH_YDS": 0.10, "RB:RUSH_ATT": 0.02, "RB:REC": 0.05,
            "RB:RUSH_REC_YDS": 0.14}}
OWN_MARGIN_CORR = {
    "NBA": {"PTS": 0.12, "REB": 0.08, "AST": 0.12, "3PM": 0.12, "PRA": 0.16, "PR": 0.13, "PA": 0.15,
            "RA": 0.13, "STOCKS": 0.08, "TOV": -0.08},
    "CBB": {"PTS": 0.13, "REB": 0.09, "AST": 0.16, "3PM": 0.11, "PRA": 0.17, "PR": 0.14, "PA": 0.17,
            "RA": 0.16, "STOCKS": 0.09, "TOV": -0.10},
    "NFL": {"QB:PASS_TD": 0.29, "QB:PASS_YDS": 0.09, "QB:PASS_ATT": -0.13, "QB:COMP": -0.03, "QB:RUSH_YDS": -0.03,
            "WR:REC_YDS": 0.07, "WR:REC": 0.0, "RB:RUSH_YDS": 0.27, "RB:RUSH_ATT": 0.26, "RB:RUSH_REC_YDS": 0.25,
            "RB:REC": -0.09}}
TOTAL_CORR["CFB"], OWN_MARGIN_CORR["CFB"] = TOTAL_CORR["NFL"], OWN_MARGIN_CORR["NFL"]


def _leg_sign(l):
    """+1 when the leg wins on a HIGH outcome (over, or the picked team's side), −1 for an under."""
    return -1 if str(l.get("pick", "")).upper() == "UNDER" else 1


def _corr_key(l):
    """Which row of the measured tables a prop leg uses (football: position + stat)."""
    st = l["stat"]
    if l["sport"] in ("NFL", "CFB"):
        st = {"TARGETS": "REC", "REC_TD": "REC_YDS", "PASS_RUSH_YDS": "PASS_YDS", "RUSH_TD": "RUSH_YDS"}.get(st, st)
        pos = str(l.get("nfl_pos") or "").upper()
        if pos not in ("QB", "RB", "WR", "TE"):
            pos = "QB" if st in ("PASS_YDS", "PASS_ATT", "COMP", "PASS_TD", "INT") else \
                "RB" if st in ("RUSH_YDS", "RUSH_ATT", "RUSH_REC_YDS") else "WR"
        return f"{'WR' if pos == 'TE' else pos}:{st}"
    return {"STL": "STOCKS", "BLK": "STOCKS"}.get(st, st)


def leg_correlation(a, b):
    """How two legs' outcomes move together (each oriented so HIGH = over / the picked team's side;
    joint_hits flips unders). Uses the measured tables above."""
    ga, gb = a.get("game_id"), b.get("game_id")
    if not ga or not gb or str(ga) != str(gb):
        return 0.0, ""
    ta, tb = a.get("kind") == "team", b.get("kind") == "team"
    fam = a["sport"]
    if ta and tb:                                  # game picks (spread / to win / total)
        if a["stat"] in ("SPREAD", "ML") and b["stat"] in ("SPREAD", "ML"):
            # covering the spread almost always means winning: one bet in two pieces
            return (0.8, "same team") if a["pick"] == b["pick"] else (-0.8, "opposite teams")
        return 0.0, ""
    if ta or tb:
        t_, p_ = (a, b) if ta else (b, a)
        key = _corr_key(p_)
        if t_["stat"] == "TOTAL":
            rho = TOTAL_CORR.get(fam, {}).get(key, 0.0)
            return (rho, "game total") if rho else (0.0, "")
        if t_["stat"] in ("SPREAD", "ML") and p_.get("home") is not None and t_.get("team"):
            own = OWN_MARGIN_CORR.get(fam, {}).get(key, 0.0) * (0.9 if t_["stat"] == "ML" else 1.0)
            if not own:
                return 0.0, ""
            same_side = (str(t_["pick"]) == str(t_["team"])) == bool(p_["home"])
            return (own, "his team's side") if same_side else (-own, "the other team's side")
        return 0.0, ""
    if a.get("player") == b.get("player"):
        return 0.0, ""
    if a.get("home") is not None and b.get("home") is not None:
        same_team = bool(a["home"]) == bool(b["home"])
    else:
        same_team = bool(a.get("my_team")) and a.get("my_team") == b.get("my_team")
    rel = "team" if same_team else "opp"
    ka, kb = sorted([_corr_key(a), _corr_key(b)])
    rho = PAIR_CORR.get(fam, {}).get((rel, ka, kb), 0.0)
    return float(np.clip(rho, -0.6, 0.6)), ("teammates" if same_team else "opponents")


def joint_hits(legs, n=40000, seed=5):
    """Simulated hit/miss table (n × legs) that respects the links between legs.
    Returns (hits, links) — links are the pairs that matter, for display."""
    L = len(legs)
    C = np.eye(L)
    links = []
    for i in range(L):
        for j in range(i + 1, L):
            rho, how = leg_correlation(legs[i], legs[j])
            if rho == 0:
                continue
            sgn = _leg_sign(legs[i]) * _leg_sign(legs[j])
            C[i, j] = C[j, i] = rho * sgn
            if abs(rho) >= 0.1:
                links.append((i, j, rho * sgn, how))
    w_, v_ = np.linalg.eigh(C)                      # keep it a valid correlation matrix
    C = (v_ * np.clip(w_, 1e-6, None)) @ v_.T
    d_ = np.sqrt(np.diag(C))
    C = C / np.outer(d_, d_)
    rng = np.random.default_rng(seed)
    Z = rng.standard_normal((n, L)) @ np.linalg.cholesky(C).T
    thr = norm.ppf(np.clip([l["prob"] for l in legs], 1e-4, 1 - 1e-4))
    return Z < thr, links


def _dist_from_hits(hits, idx):
    n = len(idx)
    return np.bincount(hits[:, idx].sum(axis=1), minlength=n + 1)[: n + 1] / hits.shape[0]


def best_entries(legs, top_legs=12, show=5, allow_same_game=None):
    """Every combo of your best legs (2 up to MAX_LEGS), scored by expected return.
    Same-game legs are linked (one blowout sinks both), so they're left out by default."""
    if allow_same_game is None:
        allow_same_game = bool(get_settings().get("allow_same_game"))
    legs = sorted(legs, key=lambda l: l["prob"], reverse=True)[:top_legs]
    hits, links = joint_hits(legs) if len(legs) >= 2 else (None, [])
    linked = bool(links) or any(leg_correlation(a, b)[0] for a, b in itertools.combinations(legs, 2))
    pos = {id(l): i for i, l in enumerate(legs)}
    rows = []
    sizes = [n for n in range(2, min(MAX_LEGS, len(legs)) + 1) if n in POWER_PAYOUTS or n in FLEX_PAYOUTS]
    skipped_same = 0
    for n in sizes:
        for combo in itertools.combinations(legs, n):
            if len({l["player"] for l in combo}) < n:
                continue
            games = [l["game_id"] for l in combo if l.get("game_id")]
            same = len(games) != len(set(games))
            if games and max(games.count(g_) for g_ in set(games)) > 2:
                continue                       # never 3+ legs riding on one game
            teams_ = [f"{l['sport']}:{str(l.get('my_team') or '').upper()}" for l in combo if l.get("my_team")]
            if teams_ and max(teams_.count(t_) for t_ in set(teams_)) > 2:
                continue                       # never 3+ legs on one team
            idx = [pos[id(l)] for l in combo]
            if same and not allow_same_game:
                # same-game legs are fine when they HELP each other (a stack), not when they fight
                pair_links = [r_ for i, j, r_, _ in links if i in idx and j in idx]
                if not pair_links or min(pair_links) < 0:
                    skipped_same += 1
                    continue
            dist = _dist_from_hits(hits, idx) if linked else _hit_distribution([l["prob"] for l in combo])
            picks = " + ".join(f"{l['player']} {l['pick'][0]}{l['line']} {l['stat']}" for l in combo)
            lk = [f"{legs[i]['player']} & {legs[j]['player']} {'move together' if r_ > 0 else 'work against each other'}"
                  f" ({r_:+.2f}, {how})" for i, j, r_, how in links if i in idx and j in idx]
            boost = float(np.prod([l.get("mult", 1) or 1 for l in combo]))
            if n in POWER_PAYOUTS:
                rows.append({"type": f"{n}-pick power", "EV per $1": dist[n] * POWER_PAYOUTS[n] * boost - 1,
                             "win chance": dist[n], "same game": same, "picks": picks,
                             "kelly": _entry_kelly(dist, n, "power", boost), "legs": combo, "links": lk})
            if n in FLEX_PAYOUTS:
                ev = sum(dist[k] * pay * boost for k, pay in FLEX_PAYOUTS[n].items()) - 1
                cash = sum(dist[k] for k, pay in FLEX_PAYOUTS[n].items() if pay >= 1)
                rows.append({"type": f"{n}-pick flex", "EV per $1": ev, "win chance": cash,
                             "same game": same, "picks": picks,
                             "kelly": _entry_kelly(dist, n, "flex", boost), "legs": combo, "links": lk})
    if not rows:
        if skipped_same and not allow_same_game:
            print("\n(Every combo doubled up on a game in a way that hurts — pick legs from more games.)")
        return pd.DataFrame()
    df = pd.DataFrame(rows).sort_values("EV per $1", ascending=False).reset_index(drop=True)
    print("\n================ Best Underdog entries (expected return) ================")
    for r in df.head(show).itertuples():
        flag = "  ⚠️ same-game legs" if r[4] else ""
        stake = suggest_stake(r.kelly) if r[2] > 0 else None
        st_txt = f"   suggested stake ${stake[0]:.2f} ({stake[1]:.1%} of bankroll)" if stake else ""
        print(f"{r.type:13s} EV {r[2]:+.1%}   cashes {r[3]:.0%}{flag}{st_txt}\n    {r.picks}")
        for lk_ in r.links:
            print(f"    🔗 {lk_}")
    safe = df[df["EV per $1"] > 0].sort_values("win chance", ascending=False)
    if len(safe) and safe.index[0] not in df.head(show).index:
        r = safe.iloc[0]
        print(f"\nSafest entry that still pays off: {r['type']}  EV {r['EV per $1']:+.1%}  "
              f"cashes {r['win chance']:.0%}\n    {r['picks']}")
    if skipped_same and not allow_same_game:
        print(f"\n({skipped_same} combos with two legs from the same game were left out — they're linked. "
              "Turn this off in Settings if you want them.)")
    if bankroll_now() <= 0:
        print("\nSet your bankroll in Settings to get a suggested stake for each entry.")
    print("\nEV above 0% = profitable long-run IF the probabilities are right. Most nights"
          " nothing clears it — that's normal, and passing is a fine choice.")
    _LAST["entries"] = df
    return df


def entry_check(legs, payout=None):
    """Your exact entry with every leg: real chance it hits and what it needs to pay."""
    n = len(legs)
    probs = [l["prob"] for l in legs]
    hits, links = joint_hits(legs)
    dist = _dist_from_hits(hits, list(range(n))) if links else _hit_distribution(probs)
    p_all = dist[n]
    p_indep = _hit_distribution(probs)[n]
    games = [l["game_id"] for l in legs if l.get("game_id")]
    print(f"\n================ Your full {n}-leg entry ================")
    for i, j, r_, how in links:
        print(f"🔗 {legs[i]['player']} & {legs[j]['player']} "
              f"{'move together' if r_ > 0 else 'work against each other'} ({r_:+.2f}, {how})")
    if links:
        print(f"   → linked legs change the all-hit chance from {p_indep:.1%} (if independent) to {p_all:.1%}")
    print(f"Chance ALL {n} hit:        {p_all:.1%}   (about 1 in {1 / p_all:,.0f})" if p_all > 0 else "Chance all hit: ~0%")
    if n >= 3:
        print(f"Chance you miss by one:  {dist[n - 1]:.1%}")
    print("Weakest legs: " + ", ".join(f"{l['player']} {l['stat']} {l['prob']:.0%}"
                                        for l in sorted(legs, key=lambda l: l["prob"])[:3]))
    fair = 1 / p_all if p_all > 0 else float("inf")
    print(f"To be worth it, Underdog must pay MORE than {fair:,.1f}x")
    pay = payout or POWER_PAYOUTS.get(n)
    if pay:
        ev = p_all * pay - 1
        print(f"At {pay:g}x: expected return {ev:+.1%} per $1 → "
              + ("✅ worth it IF the percentages are right" if ev > 0 else "❌ the payout doesn't cover the risk"))
        if ev > 0:
            stake = suggest_stake(max(0.0, (p_all * pay - 1) / (pay - 1)))
            if stake:
                print(f"Suggested stake: ${stake[0]:.2f} ({stake[1]:.1%} of your bankroll)")
    else:
        print("(Type the payout Underdog shows to see if it's worth it.)")
    if len(games) != len(set(games)):
        print("⚠️ Some legs are from the same game — their results are linked, so the real odds differ.")
    if n >= 5:
        print("Long entries are lottery tickets: every leg added cuts your chance a lot."
              " Small 2-3 leg entries of your strongest picks usually do better over time.")
    _LAST["entry_check"] = {"n": n, "p_all": p_all, "miss1": dist[n - 1] if n >= 3 else None,
                            "fair": fair, "pay": pay, "same": len(games) != len(set(games)),
                            "p_indep": p_indep,
                            "links": [f"{legs[i]['player']} & {legs[j]['player']} "
                                      f"{'move together' if r_ > 0 else 'work against each other'} ({r_:+.2f})"
                                      for i, j, r_, _h in links]}


def slate(picks, show_entries=True, payout=None):
    """Run a list of picks (dicts of analyze() arguments), rank them, build entries."""
    legs = []
    for p in picks:
        try:
            legs.append(analyze(**p, show_backtest=False, quiet=True))
        except Exception as err:  # noqa: BLE001
            print(f"Skipped {p.get('player')}: {err}")
    if not legs:
        return pd.DataFrame()
    for l in legs:
        if l.get("skip"):
            print(f"Dropped {l['player']}: {l['verdict']}")
    legs = [l for l in legs if not l.get("skip")]
    _LAST["slate"] = legs
    table = pd.DataFrame([{"sport": l["sport"], "player": l["player"], "stat": l["stat"], "line": l["line"],
                           "pick": l["pick"], "hit %": round(100 * l["prob"]), "proj": round(l["projection"], 1),
                           "status": l["status"] or "", "clears 2-pick": l["prob"] >= BREAK_EVEN["2-pick power"]}
                          for l in legs]).sort_values("hit %", ascending=False)
    print("\n================ Your picks, ranked ================")
    print(table.to_string(index=False))
    if show_entries and len(legs) >= 2:
        best_entries(legs)
        if len(legs) <= MAX_LEGS:
            entry_check(legs, payout)
    return table


# ========================================================= PICK TRACKER ===
# Everything is saved in the storage folder (My Drive/Pythia in Colab):
#   picks.csv    every prop and game pick — yours ("me") and the model's daily
#                recommendations ("model") — graded automatically after the game
#   entries.csv  your Underdog entries: legs, stake, payout, profit
# After 30 graded picks it retunes CALIBRATION from the real results.

TRACK_COLS = ["id", "logged", "kind", "source", "entry_id", "sport", "player", "stat", "line", "pick",
              "mult", "prob", "raw_prob", "projection", "agree", "factors", "team", "opponent", "game_date",
              "game_id", "status", "actual", "result", "close_line", "clv", "mv"]
ENTRY_COLS = ["entry_id", "logged", "game_date", "n", "type", "stake", "payout", "legs",
              "status", "returned", "profit"]
_LAST = {"prop": None, "slate": [], "game": None, "best": None, "entries": None, "entry_check": None,
         "ladder": None,
         "backtest": None, "pregame": None}
MIN_PICKS_TO_LEARN = 30


def tracker_path():
    if os.environ.get("PICK_LOG"):
        return os.environ["PICK_LOG"]
    path = _store_path("picks.csv")
    old = "/content/drive/MyDrive/sports_edge_picks.csv"      # earlier version saved here
    if not os.path.exists(path) and os.path.exists(old):
        import shutil
        shutil.copy(old, path)
    return path


def entries_path():
    return os.path.join(os.path.dirname(os.path.abspath(tracker_path())), "entries.csv")


def _read_csv(path, cols, defaults):
    if os.path.exists(path):
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        for c in cols:
            if c not in df.columns:
                df[c] = defaults.get(c, "")
        df = df[cols].copy()
        for c, v in defaults.items():
            df[c] = df[c].replace("", v)
        return df
    return pd.DataFrame(columns=cols)


_PICKS_LOCK = threading.RLock()   # picks.csv / entries.csv: one read-modify-write at a time


def _locked(fn):
    import functools

    @functools.wraps(fn)
    def run(*a, **k):
        with _PICKS_LOCK:
            return fn(*a, **k)
    return run


def load_picks():
    return _read_csv(tracker_path(), TRACK_COLS, {"kind": "prop", "source": "me", "mult": "1"})


def save_picks(df):
    with _LOCK:
        df.to_csv(tracker_path(), index=False)
    _mark_dirty()


def load_entries():
    return _read_csv(entries_path(), ENTRY_COLS, {})


def save_entries(df):
    with _LOCK:
        df.to_csv(entries_path(), index=False)
    _mark_dirty()


def _next_id(df, col="id"):
    ids = pd.to_numeric(df[col], errors="coerce") if len(df) else pd.Series(dtype=float)
    return int(ids.max()) + 1 if len(ids.dropna()) else 1


def _uncalibrate(p):
    return float(np.clip(0.5 + (p - 0.5) / max(CALIBRATION, 0.05), 0.01, 0.99))


@_locked
def _add_pick(row):
    """Insert unless the same pick (same source) is already saved. Returns (id, is_new)."""
    df = load_picks()
    key = ["kind", "source", "player", "stat", "line", "pick", "game_date"]
    if row.get("source") == "model":
        # the daily slate runs several times a day (and days ahead); a moving line used to save the
        # SAME bet again each run, counting it 2-3 times in the record. The first save stands.
        key = [k for k in key if k != "line"]
    if len(df):
        same = np.ones(len(df), dtype=bool)
        for k in key:
            same &= df[k].astype(str).values == str(row[k])
        if same.any():
            idx = np.flatnonzero(same)[0]
            if row.get("entry_id") and not df.iloc[idx]["entry_id"]:
                df.iloc[idx, df.columns.get_loc("entry_id")] = str(row["entry_id"])
                save_picks(df)
            return int(df.iloc[idx]["id"]), False
    row = {c: row.get(c, "") for c in TRACK_COLS} | {"id": _next_id(df), "logged": str(_day().date())}
    df = pd.concat([df, pd.DataFrame([{k: str(v) for k, v in row.items()}])], ignore_index=True)
    save_picks(df)
    return row["id"], True


def _prop_row(r, source="me", entry_id=""):
    return {
        "kind": "prop", "source": source, "entry_id": entry_id, "sport": r["sport"], "player": r["player"],
        "stat": r["stat"], "line": r["line"], "pick": r["pick"], "mult": r.get("mult", 1),
        "prob": round(r["prob"], 4), "raw_prob": round(r.get("raw_prob", r["prob"]), 4),
        "projection": round(r["projection"], 2), "agree": f"{r.get('agree', '')}-{r.get('against', '')}",
        "factors": ";".join([f"{k}{'+' if t == r['pick'] else '-'}" for k, t in r.get("factors", [])]
                            + [f"out={'|'.join(d.split(':')[0].strip() for d in r.get('tm_detail', []))}",
                               "mkt=" + ("books" if (r.get("market") or {}).get("n_books")
                                         else "pp" if r.get("market") else "none")]),
        "team": r.get("team", ""), "opponent": r.get("opponent", ""), "game_date": r["game_date"],
        "game_id": r.get("game_id") or "", "status": r.get("status", ""), "mv": MODEL_GEN}


def _team_row(l, source="me", entry_id=""):
    """A game-pick leg (from team_leg) as a picks.csv row."""
    return {"kind": "team", "source": source, "entry_id": entry_id, "sport": l["sport"], "player": l["player"],
            "stat": l["stat"], "line": l["line"], "pick": l["pick"], "mult": 1,
            "prob": round(l["prob"], 4), "raw_prob": round(_uncalibrate(l["prob"]), 4),
            "projection": round(float(l.get("projection", float("nan"))), 2), "agree": l.get("agree", ""),
            "team": l.get("team", ""), "opponent": l.get("opponent", ""), "game_date": l["game_date"],
            "game_id": l.get("game_id") or "", "mv": MODEL_GEN}


def _save_leg(l, source="me", entry_id=""):
    """Save one leg (prop or game pick). Returns (pick id, is_new)."""
    return _add_pick(_team_row(l, source, entry_id) if l.get("kind") == "team" else _prop_row(l, source, entry_id))


def log_pick(r, source="me", entry_id=""):
    """Save one analyze() result."""
    if not r:
        return "Nothing to save — run a pick first."
    pid, new = _save_leg(r, source, entry_id)
    tag = "" if source == "me" else " (model pick)"
    what = r.get("label") or f"{r['pick']} {r['line']} {r['stat']}"
    return (f"✅ Saved #{pid}: " if new else f"Already saved #{pid}: ") + \
        f"{r['player']} {what} ({r['game_date']}){tag}"


def log_team_bet(sport, ga, bet, source="me"):
    """Save a game pick (spread / total / moneyline)."""
    g = ga["game"]
    gday = pd.Timestamp(g["date"]).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize()
    pid, new = _add_pick({
        "kind": "team", "source": source, "sport": sport, "player": f"{ga['away']} @ {ga['home']}",
        "stat": bet["market"], "line": bet["line"], "pick": bet["pick"], "mult": 1,
        "prob": round(bet["prob"], 4), "raw_prob": round(_uncalibrate(bet["prob"]), 4),
        "projection": round(ga["model"]["margin"] if bet["market"] != "TOTAL" else ga["model"]["total"], 2),
        "agree": sum(1 for t, _ in ga["reasons"] if t == bet["pick"]),
        "team": ga["home"], "opponent": ga["away"], "game_date": str(gday.date()), "game_id": g["id"],
        "mv": MODEL_GEN})
    tag = "" if source == "me" else " (model pick)"
    return (f"✅ Saved #{pid}: " if new else f"Already saved #{pid}: ") + \
        f"{ga['away']} @ {ga['home']} — {bet['label']} ({bet['market']}){tag}"


def _grade(pick, line, actual):
    if actual == line:
        return "PUSH"
    return "WIN" if (actual > line) == (pick == "OVER") else "LOSS"


def _final_score(sport, game_id, game_date):
    gday = pd.Timestamp(game_date)
    for d in (gday, gday + pd.Timedelta(days=1), gday - pd.Timedelta(days=1)):
        for ev in espn_scoreboard(sport, d):
            g = _parse_event(ev)
            if g and g["id"] == str(game_id):
                return g if g["completed"] else None
    return None


def _grade_team(r):
    if str(r["sport"]) in TEN_TOURS:
        return ten_grade(r)
    if str(r["sport"]).startswith("SOC"):
        return soc_grade(r)
    g = _final_score(r["sport"], r["game_id"], r["game_date"])
    if g is None:
        return None, None
    H, A = g["home"], g["away"]
    pick_home = r["pick"] in (_short(H), H["abbr"], H["name"])
    margin = (H["score"] - A["score"]) * (1 if pick_home else -1)
    line = _num(r["line"])
    if r["stat"] == "SPREAD":
        v = margin + line
        return margin, "PUSH" if v == 0 else "WIN" if v > 0 else "LOSS"
    if r["stat"] == "TOTAL":
        total = H["score"] + A["score"]
        return total, _grade(r["pick"], line, total)
    return margin, "WIN" if margin > 0 else "LOSS" if margin < 0 else "PUSH"   # moneyline


def closing_value(r):
    """(closing line, CLV). Positive CLV = you got a better number than the market
    settled on — the best early sign of a real edge."""
    line = _num(r["line"])
    if r["kind"] == "team" and (str(r["sport"]) in TEN_TOURS or str(r["sport"]).startswith("SOC")):
        return np.nan, np.nan
    if r["kind"] == "team":
        L = historical_lines(r["sport"], r["game_id"])
        if not L:
            return np.nan, np.nan
        home = r["team"]
        if r["stat"] == "SPREAD":
            close = L["spread_close"] if r["pick"] == home else -L["spread_close"]
            return close, line - close            # more points than the close = good
        if r["stat"] == "TOTAL":
            close = L["total_close"]
            return close, (close - line) if r["pick"] == "OVER" else (line - close)
        close = L["ml_home_close"] if r["pick"] == home else L["ml_away_close"]
        p_then, p_close = _american_to_prob(line), _american_to_prob(close)
        return close, 100 * (p_close - p_then)    # price got shorter after you bet = good
    close = closing_prop_line(r["sport"], r["player"], r["stat"], r["game_date"])
    if np.isnan(close):
        return np.nan, np.nan
    return close, (close - line) if r["pick"] == "OVER" else (line - close)


def grade_picks(verbose=True):
    """Look up results for every pending pick whose game is over, then grade entries."""
    fresh_memory(force=True)
    df = load_picks()
    today = _day()
    notes, graded = [], 0
    for idx in df.index[df["result"].astype(str).str.strip() == ""]:
        r = df.loc[idx]
        gday = pd.Timestamp(r["game_date"]).normalize()
        if gday >= today:
            continue
        try:
            if r["kind"] == "team":
                actual, res = _grade_team(r)
                if res is None:
                    notes.append(f"#{r['id']} {r['player']}: final score not in yet")
                    continue
            else:
                actual, st_ = _prop_actual(r["sport"], r["player"], r["stat"], r["team"].strip(), gday)
                if st_ != "ok":
                    if st_ == "dnp":
                        df.loc[idx, "result"] = "VOID"
                        notes.append(f"#{r['id']} {r['player']}: his team's game is over and he didn't play "
                                     f"(out/injured) → VOID. Underdog voids it too — if they didn't, set it by hand")
                    elif st_ == "nogame":
                        notes.append(f"#{r['id']} {r['player']}: his team didn't play on {gday.date()} — the "
                                     f"pick's date or team is off; delete it or set it by hand")
                    else:
                        notes.append(f"#{r['id']} {r['player']}: box score not posted yet, try later")
                    continue
                res = _grade(r["pick"], float(r["line"]), actual)
            df.loc[idx, "actual"] = f"{actual:g}"
            df.loc[idx, "result"] = res
            try:
                close, clv = closing_value(r)
                if not np.isnan(close):
                    df.loc[idx, "close_line"] = f"{close:g}"
                    df.loc[idx, "clv"] = f"{clv:+.2f}"
            except Exception:  # noqa: BLE001
                pass
            graded += 1
            notes.append(f"#{r['id']} {r['player']} {r['pick']} {r['line']} {r['stat']}: {actual:g} → {res}")
        except Exception as err:  # noqa: BLE001
            notes.append(f"#{r['id']} {r['player']}: couldn't grade ({err}) — set it by hand")
    # the lookups above can take a while; merge only the graded columns into the CURRENT file so
    # picks saved meanwhile (a ticket, a Best bets save) aren't overwritten
    with _PICKS_LOCK:
        cur = load_picks()
        cols = ["actual", "result", "close_line", "clv"]
        upd = df.set_index("id")[cols]
        cur = cur.set_index("id")
        both = cur.index.intersection(upd.index)
        changed = both[(upd.loc[both, "result"].astype(str).str.strip() != "")
                       & (cur.loc[both, "result"].astype(str).str.strip() == "")]
        cur.loc[changed, cols] = upd.loc[changed, cols]
        save_picks(cur.reset_index())
    df = load_picks()
    ent = grade_entries()
    learned = learn_calibration(df)
    try:
        n_sh = grade_shadow()
    except Exception:  # noqa: BLE001
        n_sh = 0
    msg = f"Graded {graded} pick(s)." + (f" Also graded {n_sh} props the model checked (real-line record)."
                                         if n_sh else "") + ("\n" + "\n".join(notes) if notes else "")
    if ent:
        msg += "\n\n" + ent
    if learned:
        msg += f"\n\n{learned}"
    if verbose:
        print(msg)
    return msg


@_locked
def set_result(pick_id, actual):
    df = load_picks()
    m_ = pd.to_numeric(df["id"], errors="coerce") == int(pick_id)
    if not m_.any():
        return f"No pick #{pick_id}."
    r = df[m_].iloc[0]
    if r["kind"] == "team" and r["stat"] in ("SPREAD", "ML"):
        v = float(actual) + (float(r["line"]) if r["stat"] == "SPREAD" else 0)
        res = "PUSH" if v == 0 else "WIN" if v > 0 else "LOSS"
    else:
        res = _grade(r["pick"], float(r["line"]), float(actual))
    df.loc[m_, "actual"] = f"{float(actual):g}"
    df.loc[m_, "result"] = res
    save_picks(df)
    grade_entries()
    learn_calibration(df)
    return f"#{pick_id} set: {float(actual):g} → {res}" + \
        ("  (for game picks enter the picked team's winning margin, or the total)" if r["kind"] == "team" else "")


@_locked
def delete_pick(pick_id):
    df = load_picks()
    keep = pd.to_numeric(df["id"], errors="coerce") != int(pick_id)
    if keep.all():
        return f"No pick #{pick_id}."
    save_picks(df[keep])
    return f"Deleted #{pick_id}."


# ----- shadow log: EVERY prop Best bets checks is saved and graded later, not just
# the ones it recommends — so you get a real record against real Underdog lines.

SHADOW_COLS = ["ts", "sport", "player", "stat", "line", "pick", "prob", "raw_prob", "projection",
               "agree", "factors", "team", "opponent", "game_date", "game_id", "recommended", "actual", "result",
               "model_p", "mkt_p", "sd", "mv", "adj_raw", "adj_used"]   # model-alone and sportsbook chance of OVER, the spread used,
#                                                and which version of the math made it (MODEL_GEN)


def shadow_path():
    return os.path.join(os.path.dirname(os.path.abspath(tracker_path())), "shadow.csv")


def load_shadow():
    return _read_csv(shadow_path(), SHADOW_COLS, {})


def log_shadow(results, recommended_keys=()):
    if not results:
        return
    with _LOCK:
        df = load_shadow()
        ts = pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M")
        rows = []
        for r in results:
            rows.append({"ts": ts, "sport": r["sport"], "player": r["player"], "stat": r["stat"],
                         "line": r["line"], "pick": r["pick"], "prob": round(r["prob"], 4),
                         "raw_prob": round(r.get("raw_prob", r["prob"]), 4), "projection": round(r["projection"] - r.get("bias_adj", 0.0), 2),
                         "agree": f"{r.get('agree', '')}-{r.get('against', '')}",
                         "factors": ";".join(f"{k}{'+' if t == r['pick'] else '-'}" for k, t in r.get("factors", [])),
                         "team": r.get("team", ""), "opponent": r.get("opponent", ""), "game_date": r["game_date"],
                         "game_id": r.get("game_id") or "",
                         "recommended": int((r["player"], r["stat"]) in recommended_keys), "actual": "", "result": "",
                         "model_p": round(float(r.get("model_p_over", np.nan)), 4) if r.get("model_p_over") is not None else "",
                         "mkt_p": round(float((r.get("market") or {})["p_over"]), 4)
                         if (r.get("market") or {}).get("n_books") else "",
                         "sd": round(float(r.get("spread") or 0), 3) or "", "mv": MODEL_GEN,
                         "adj_raw": round(float(r.get("raw_adj", 1.0)), 4), "adj_used": round(float(r.get("total_adj", 1.0)), 4)})
        new = pd.DataFrame([{k: str(v) for k, v in x.items()} for x in rows])
        if len(df) and (new["mkt_p"] == "").any():
            key_ = ["sport", "player", "stat", "line", "game_date"]
            had = df[df["mkt_p"] != ""].drop_duplicates(key_, keep="last").set_index(key_)["mkt_p"]
            idx = pd.MultiIndex.from_frame(new[key_])
            old = pd.Series(idx.map(lambda k: had.get(k, "")), index=new.index).fillna("")
            new["mkt_p"] = new["mkt_p"].where(new["mkt_p"] != "", old)
        df = pd.concat([df, new], ignore_index=True)
        # keep the latest check of each prop per day
        df = df.drop_duplicates(["sport", "player", "stat", "line", "game_date"], keep="last")
        df.to_csv(shadow_path(), index=False)
        _mark_dirty()


def _team_game_state(sport, team_obj, gday):
    """'final' if the team's game on that day is over, 'pending' if it isn't yet,
    'none' if the team had no game that day (None if the schedule can't be read)."""
    if not team_obj:
        return None
    try:
        sc = team_schedule(sport, team_obj["id"], _season_start(gday))
    except Exception:  # noqa: BLE001
        return None
    day = sc[sc["date"].dt.normalize() == gday]
    if day.empty:
        return "none"
    return "final" if day["completed"].all() else "pending"


def _prop_actual(sport, player, stat, team, gday):
    """(value, 'ok'|'dnp'|'pending'|'nogame') for a player's stat on a day.
    'dnp' as soon as his team's game is final and he isn't in the box score (sat out / injured),
    'nogame' if his team didn't play that day (the pick's date or team is wrong)."""
    _, loader = SPORTS[sport]
    when = gday + pd.Timedelta(days=1)
    seen = []          # teams we looked him up on

    def day_rows(tm):
        try:
            data = loader(player, stat, team=tm or None, date=when)
        except ValueError as err:
            # "No games found for X with TEAM" = he's on that roster but hasn't played a game
            # for them we can read (just traded, or hurt since the trade)
            if sport in ("NBA", "CBB") and str(err).startswith("No games found"):
                t_ = espn_team(sport, tm) if tm else (_find_nba_team(player) if sport == "NBA" else None)
                if t_:
                    seen.append(t_)
                    return None
            raise
        if data.get("team_obj"):
            seen.append(data["team_obj"])
        logs = data["logs"]
        return logs[pd.to_datetime(logs["GAME_DATE"]).dt.normalize() == gday]

    first_err = None
    try:
        hit = day_rows(team)
    except ValueError as err:
        if not (team and sport == "NBA"):
            raise
        hit, first_err = None, err
    # the team saved on the pick can be wrong (a trade, or the opponent's name got saved) —
    # an NBA player can be found on today's rosters without it
    if (hit is None or hit.empty) and team and sport == "NBA":
        try:
            alt = day_rows(None)
            if alt is not None and not alt.empty:
                hit = alt
        except ValueError:
            if first_err is not None and not seen:
                raise first_err
    if hit is not None and not hit.empty:
        return float(hit["TARGET"].iloc[0]), "ok"
    # his current roster team decides (it's looked up last); the saved team only counts if
    # the roster team had no game that day (he was traded after the pick)
    states = [_team_game_state(sport, t_, gday) for t_ in reversed(seen)]
    for s_ in states:
        if s_ == "final":
            return None, "dnp"
        if s_ == "pending":
            return None, "pending"
    if states and all(s_ == "none" for s_ in states):
        return None, "nogame"
    return None, ("dnp" if gday < _day() - pd.Timedelta(days=4) else "pending")


def grade_shadow():
    """Grade every checked prop whose game is over (runs in the background of Grade)."""
    df = load_shadow()
    if df.empty:
        return 0
    today = _day()
    todo = [i for i in df.index[df["result"].astype(str).str.strip() == ""]
            if pd.Timestamp(df.at[i, "game_date"]).normalize() < today]

    def one(i):
        r = df.loc[i]
        try:
            return i, _prop_actual(r["sport"], r["player"], r["stat"], r["team"].strip(),
                                   pd.Timestamp(r["game_date"]).normalize())
        except Exception:  # noqa: BLE001
            return i, (None, "error")
    n = 0
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=PROP_WORKERS) as ex:
        for i, (val, st) in ex.map(one, todo):
            if st == "ok":
                df.at[i, "actual"] = f"{val:g}"
                df.at[i, "result"] = _grade(df.at[i, "pick"], float(df.at[i, "line"]), val)
                n += 1
            elif st == "dnp":
                df.at[i, "result"] = "VOID"
    with _LOCK:
        df.to_csv(shadow_path(), index=False)
        _mark_dirty()
    return n


# ============================================================= PROP REPLAY =====
# "Would today's math have been right last week?" For every Underdog line the app saved on past days,
# re-run the CURRENT model as if the game hadn't happened yet — only games before that day, no injury
# report / sportsbook odds / forecast from today — then grade it against what really happened.
# Nothing is fitted to these results game by game (that would be memorizing): they only feed the same
# slow, shrunk learning that real graded props feed (over/under lean, per-stat correction, confidence,
# switched-off pick types, the combined cap). Free — no credits. Runs by itself once a day, and redoes
# everything whenever the math changes (MODEL_GEN).
REPLAY_DAYS = 21          # how far back it replays (only days the app saved Underdog's board)
REPLAY_MAX = 600          # props per daily run (newest days first) — keeps it light on the CPU
REPLAY_WORKERS = 3        # fewer than a scan uses, so it never slows down your own runs


def replay_path():
    return os.path.join(os.path.dirname(os.path.abspath(tracker_path())), "replay.csv")


def load_replay():
    return _read_csv(replay_path(), SHADOW_COLS, {})


def load_graded_all():
    """Every graded prop the learning may use: real checks first, then replays of lines the app
    saw but never checked with the current math."""
    sh = load_shadow()
    try:
        rp = load_replay()
    except Exception:  # noqa: BLE001
        return sh
    if rp.empty:
        return sh
    key = ["sport", "player", "stat", "line", "game_date"]
    real = sh[sh["result"].isin(["WIN", "LOSS", "PUSH"])]
    gen_real = pd.to_numeric(real["mv"], errors="coerce").fillna(0)
    have = set(map(tuple, real[gen_real >= MODEL_GEN][key].astype(str).values))
    rp = rp[[tuple(x) not in have for x in rp[key].astype(str).values]]
    return pd.concat([sh, rp], ignore_index=True)


def replay_props(days=REPLAY_DAYS, max_props=REPLAY_MAX, progress=None):
    """Re-run the current math on past days' real Underdog lines and grade them. Returns a summary."""
    today = _day()
    old = load_replay()
    key = ["sport", "player", "stat", "line", "game_date"]
    done = set()
    if len(old):
        ok_ = old[(pd.to_numeric(old["mv"], errors="coerce").fillna(0) >= MODEL_GEN)
                  & old["result"].isin(["WIN", "LOSS", "PUSH", "VOID"])]
        done = set(map(tuple, ok_[key].astype(str).values))
        old = ok_                      # replays made with older math are redone
    todo = []
    for back in range(1, days + 1):
        d = today - pd.Timedelta(days=back)
        h = board_history(d)
        if h.empty:
            continue
        h = h.drop_duplicates(["sport", "player", "stat"], keep="first")   # the line as first posted
        for r in h.itertuples(index=False):
            if r.sport not in SPORTS or r.stat not in SPORTS[r.sport][0]:
                continue
            k = (r.sport, r.player, r.stat, str(float(r.line)), str(d.date()))
            if k in done:
                continue
            todo.append({"sport": r.sport, "player": r.player, "stat": r.stat, "line": float(r.line),
                         "game_date": str(d.date())})
            if len(todo) >= max_props:
                break
        if len(todo) >= max_props:
            break
    if not todo:
        return "replay: nothing new to replay"
    n_done = [0]

    def one(c):
        _REPLAY.on = True
        _REPLAY.date = c["game_date"]
        try:
            r = analyze(c["sport"], c["player"], c["stat"], c["line"], game_date=c["game_date"],
                        show_backtest=False, quiet=True)
        except Exception:  # noqa: BLE001
            return None
        finally:
            _REPLAY.on = False
        try:
            val, st = _prop_actual(c["sport"], c["player"], c["stat"], r.get("my_team") or "",
                                   pd.Timestamp(c["game_date"]).normalize())
        except Exception:  # noqa: BLE001
            return None
        n_done[0] += 1
        if progress and n_done[0] % 25 == 0:
            try:
                progress(n_done[0] / len(todo), f"replayed {n_done[0]} of {len(todo)}")
            except Exception:  # noqa: BLE001
                pass
        if st not in ("ok", "dnp"):
            return None
        return {"ts": "replay", "sport": c["sport"], "player": c["player"], "stat": c["stat"],
                "line": str(float(c["line"])), "pick": r["pick"], "prob": round(r["prob"], 4),
                "raw_prob": round(r.get("raw_prob", r["prob"]), 4),
                "projection": round(r["projection"] - r.get("bias_adj", 0.0), 2),
                "agree": f"{r.get('agree', '')}-{r.get('against', '')}",
                "factors": ";".join(f"{k}{'+' if t == r['pick'] else '-'}" for k, t in r.get("factors", [])),
                "team": r.get("my_team", ""), "opponent": r.get("opponent", ""), "game_date": c["game_date"],
                "game_id": r.get("game_id") or "", "recommended": int(bool(r.get("skip")) is False and r["prob"] >= 0.577),
                "actual": f"{val:g}" if st == "ok" else "",
                "result": _grade(r["pick"], c["line"], val) if st == "ok" else "VOID",
                "model_p": round(float(r.get("model_p_over", r["prob"])), 4),
                "mkt_p": round(float(r["market"]["p_over"]), 4) if (r.get("market") or {}).get("n_books") else "",
                "sd": round(float(r.get("spread") or 0), 3), "mv": MODEL_GEN,
                "adj_raw": round(float(r.get("raw_adj", 1.0)), 4), "adj_used": round(float(r.get("total_adj", 1.0)), 4),
                "skip": int(bool(r.get("skip")))}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=REPLAY_WORKERS) as ex:
        rows = [x for x in ex.map(one, todo) if x]
    new = pd.DataFrame(rows)
    skipped = new[new.get("skip", 0) == 1] if len(new) else new
    if len(new):
        new = new[new["skip"] == 0].drop(columns=["skip"])
    allr = pd.concat([old, new.astype(str)], ignore_index=True) if len(new) else old
    allr = allr.drop_duplicates(key, keep="last")
    allr = allr[allr["game_date"] >= str((today - pd.Timedelta(days=60)).date())]
    with _LOCK:
        allr.to_csv(replay_path(), index=False)
        _mark_dirty()
    return "replay: " + replay_summary(allr) + (f" ({len(skipped)} skipped as SKIP)" if len(skipped) else "")


def replay_summary(df=None):
    df = load_replay() if df is None else df
    g = df[df["result"].isin(["WIN", "LOSS"])].copy()
    if g.empty:
        return "no replayed props graded yet"
    g["p"] = pd.to_numeric(g["prob"], errors="coerce")
    strong = g[g["p"] >= 0.577]
    w = int((strong["result"] == "WIN").sum())
    txt = f"{len(g)} past props replayed with today's math"
    if len(strong):
        txt += (f"; the ones it would have starred (57.7%+) went {w}-{len(strong) - w} "
                f"({w / len(strong):.0%}, it expected {strong['p'].mean():.0%})")
    return txt


def shadow_report():
    """How the model does on EVERY prop it checked, against the real Underdog line."""
    df = load_shadow()
    g = df[df["result"].isin(["WIN", "LOSS"])].copy()
    out = {"checked": len(df), "graded": len(g), "pending": int((df["result"].astype(str) == "").sum())}
    if g.empty:
        return out
    g["p"] = pd.to_numeric(g["prob"], errors="coerce")
    g["win"] = (g["result"] == "WIN").astype(float)
    out["all"] = float(g["win"].mean())
    out["buckets"] = [(str(b_), len(grp), float(grp["p"].mean()), float(grp["win"].mean()))
                      for b_, grp in g.groupby(pd.cut(g["p"], [0, 0.55, 0.6, 0.65, 0.7, 0.8, 1.0]), observed=True)]
    be = BREAK_EVEN["2-pick power"]
    for label, mask in (("57.7%+ (Normal bar)", g["p"] >= be), ("60%+", g["p"] >= 0.60), ("65%+", g["p"] >= 0.65),
                        ("Recommended", g["recommended"].astype(str) == "1")):
        sub = g[mask]
        out.setdefault("cuts", []).append((label, len(sub), float(sub["win"].mean()) if len(sub) else np.nan))
    out["by_stat"] = [(st, len(grp), float(grp["win"].mean())) for st, grp in
                      sorted(g.groupby("stat"), key=lambda kv: -len(kv[1]))[:10]]
    out["by_side"] = [(pk, len(grp), float(grp["win"].mean())) for pk, grp in g.groupby("pick")]
    return out


# ----- Underdog entries

# ----- importing a ticket you already played (so the tracker and the learning see it)

_TICKET_STATS = {
    "points": "PTS", "pts": "PTS", "rebounds": "REB", "rebs": "REB", "assists": "AST", "asts": "AST",
    "3pointersmade": "3PM", "3ptmade": "3PM", "threes": "3PM", "3pm": "3PM", "threepointersmade": "3PM",
    "ptsrebsasts": "PRA", "pra": "PRA", "pointsrebounds": "PR", "pointsassists": "PA",
    "reboundsassists": "RA", "pointsreboundsandassists": "PRA", "blocksandsteals": "STOCKS",
    "blockssteals": "STOCKS", "rushingreceivingyards": "RUSH_REC_YDS", "passingrushingyards": "PASS_RUSH_YDS", "pointsreboundsassists": "PRA", "ptsrebs": "PR", "pr": "PR",
    "ptsasts": "PA", "pa": "PA", "rebsasts": "RA", "ra": "RA", "steals": "STL", "stl": "STL",
    "blocks": "BLK", "blockedshots": "BLK", "blk": "BLK", "turnovers": "TOV", "tov": "TOV",
    "blksstls": "STOCKS", "stocks": "STOCKS", "passingyards": "PASS_YDS", "passyards": "PASS_YDS",
    "passyds": "PASS_YDS", "passingtds": "PASS_TD", "passtds": "PASS_TD", "passingtouchdowns": "PASS_TD",
    "passingattempts": "PASS_ATT", "passattempts": "PASS_ATT", "completions": "COMP",
    "passcompletions": "COMP", "interceptions": "INT", "ints": "INT", "rushingyards": "RUSH_YDS",
    "rushyards": "RUSH_YDS", "rushyds": "RUSH_YDS", "rushingattempts": "RUSH_ATT", "rushattempts": "RUSH_ATT",
    "receivingyards": "REC_YDS", "recyards": "REC_YDS", "recyds": "REC_YDS", "receptions": "REC",
    "rushrecyards": "RUSH_REC_YDS", "rushrecyds": "RUSH_REC_YDS", "rushreceivingyards": "RUSH_REC_YDS",
    "passrushyards": "PASS_RUSH_YDS", "passrushyds": "PASS_RUSH_YDS",
}
_SIDE_WORDS = {"higher": "OVER", "over": "OVER", "more": "OVER", "o": "OVER",
               "lower": "UNDER", "under": "UNDER", "less": "UNDER", "u": "UNDER"}


def _ticket_stat(words):
    import re
    w = re.sub(r"[^a-z0-9]", "", " ".join(words).lower())
    if not w:
        return None
    up = " ".join(words).upper().replace(" ", "_")
    for codes, _ in SPORTS.values():
        if up in codes:
            return up
    return _TICKET_STATS.get(w) or _TICKET_STATS.get(w.rstrip("s"))


def parse_ticket(text, default_sport="NBA"):
    """Lines like  'Ty Jerome Higher 21.5 Points'  or  'NBA, Ty Jerome, PTS, 21.5, lower'.
    Returns (picks, lines it couldn't read)."""
    import re
    out, bad = [], []
    for raw in str(text or "").splitlines():
        line = raw.strip().strip("•-*").strip()
        if not line or line.startswith("#"):
            continue
        toks = [t for t in re.split(r"[,\s]+", line) if t]
        sport, side, num, rest = default_sport, None, None, []
        for t in toks:
            tl = t.lower()
            if t.upper() in SPORTS and sport == default_sport and not rest:
                sport = t.upper()
            elif tl in _SIDE_WORDS and side is None:
                side = _SIDE_WORDS[tl]
            elif num is None and re.fullmatch(r"\d+(\.\d+)?", t):
                num = float(t)
            else:
                rest.append(t)
        stat, player = None, None
        for i in range(1, len(rest)):          # player first, then the stat …
            st = _ticket_stat(rest[i:])
            if st:
                stat, player = st, " ".join(rest[:i])
                break
        if not stat:
            for i in range(len(rest) - 1, 0, -1):   # … or the stat first, then the player
                st = _ticket_stat(rest[:i])
                if st:
                    stat, player = st, " ".join(rest[i:])
                    break
        if not (stat and player and side and num is not None):
            bad.append(line)
            continue
        if stat not in STATS.get(sport, []):    # e.g. "passing yards" on an NBA default → football
            sport = next((sp for sp in (["NFL", "CFB"] if sport in ("NBA", "CBB") else ["NBA", "CBB"])
                          if stat in STATS.get(sp, [])), sport)
        out.append({"sport": sport, "player": player, "stat": stat, "line": num, "pick": side})
    return out, bad


def import_ticket(text, sport="NBA", date=None, entry_type="power", stake=0.0, payout=None, progress=None):
    """Save a ticket you already played: every leg becomes one of YOUR picks (graded automatically
    after the games), and the whole thing becomes an entry if it has 2+ legs."""
    picks, bad = parse_ticket(text, sport or "NBA")
    if not date:
        # after midnight Eastern (11 PM Central) "today" has flipped, but a ticket you're adding
        # then is almost always from the games that just ended — use yesterday until 6 AM Eastern
        now_et = pd.Timestamp.now(tz="America/New_York")
        if now_et.hour < 6:
            date = str((now_et.tz_localize(None).normalize() - pd.Timedelta(days=1)).date())
    if not picks:
        return ("Couldn't read any picks. One per line, like:\n  Ty Jerome Higher 21.5 Points\n"
                "  NBA, Josh Allen, PASS_YDS, 245.5, lower")
    day = str(_day(date).date())
    legs, msgs = [], []
    done = [0]

    def look(pk):
        try:
            return analyze(pk["sport"], pk["player"], pk["stat"], pk["line"], game_date=day, quiet=True)
        finally:
            with _LOCK:
                done[0] += 1
                if progress:
                    try:
                        progress(done[0] / len(picks), f"Looking up leg {done[0]} of {len(picks)}…")
                    except Exception:  # noqa: BLE001
                        pass
    if progress:
        try:
            progress(0, f"Looking up {len(picks)} legs (first look at a team downloads its games)…")
        except Exception:  # noqa: BLE001
            pass
    found = _parallel(look, picks, workers=PROP_WORKERS)
    for pk, r in zip(picks, found):
        if isinstance(r, Exception) or not isinstance(r, dict):
            msgs.append(f"⚠️ {pk['player']} {pk['stat']}: couldn't look him up ({str(r)[:60]}) — saved without "
                        "the model's numbers")
            r = {"sport": pk["sport"], "player": pk["player"], "stat": pk["stat"], "line": pk["line"],
                 "pick": pk["pick"], "prob": 0.5, "raw_prob": 0.5, "projection": float("nan"), "game_date": day}
        if r.get("pick") != pk["pick"]:          # YOUR side, with the model's chance for that side
            r = dict(r, pick=pk["pick"], prob=1 - r["prob"], raw_prob=1 - r.get("raw_prob", r["prob"]),
                     factors=[])
            msgs.append(f"ℹ️ {pk['player']} {pk['pick']} {pk['line']:g} {pk['stat']}: the model leaned the other "
                        f"way ({r['prob']:.0%} for your side)")
        legs.append(r)
    etype = str(entry_type or "power").lower()
    if etype in ("power", "flex") and len(legs) > MAX_LEGS:
        msgs.insert(0, f"ℹ️ {len(legs)} legs is more than one Underdog entry ({MAX_LEGS} max), so they were saved "
                       "as separate picks (no stake). Add each real ticket on its own to track its money.")
        etype = "picks only"
    if len(legs) >= 2 and etype in ("power", "flex"):
        msgs.insert(0, log_entry(legs, entry_type or "power", stake or 0, payout or None))
    else:   # "picks only" — several tickets at once, or a single leg
        saved = [log_pick(l, source="me") for l in legs]
        msgs = [f"✅ Saved {sum(1 for m_ in saved if m_.startswith('✅'))} new pick(s) "
                f"({sum(1 for m_ in saved if m_.startswith('Already'))} already saved)."] + msgs + saved
    if bad:
        msgs.append("Couldn't read: " + " | ".join(bad))
    msgs.append("They'll be graded automatically the day after the games (or press My picks → Grade finished picks).")
    return "\n\n".join(msgs)


@_locked
def log_entry(legs, entry_type="power", stake=0.0, payout=None):
    """Save an Underdog entry: every leg goes into picks.csv linked to the entry."""
    return _log_entry(legs, entry_type, stake, payout)[0]


@_locked
def _log_entry(legs, entry_type="power", stake=0.0, payout=None):
    """Returns (message, entry id or None, ids of picks this created)."""
    legs = [l for l in legs if l]
    if len(legs) < 2:
        return "An entry needs at least 2 legs — rank your picks first.", None, []
    if len(legs) > MAX_LEGS:
        return f"Max {MAX_LEGS} legs.", None, []
    if entry_type.lower() == "flex" and len(legs) < 3:
        return "Flex entries need at least 3 legs on Underdog.", None, []
    ents = load_entries()
    eid = _next_id(ents, "entry_id")
    ids, new_ids = [], []
    for l in legs:
        pid, new = _save_leg(l, "me", eid)
        ids.append(str(pid))
        if new:
            new_ids.append(str(pid))
    n = len(legs)
    entry_type = entry_type.lower()
    pay = float(payout) if payout else (POWER_PAYOUTS.get(n) if entry_type == "power"
                                        else FLEX_PAYOUTS.get(n, {}).get(n))
    row = {"entry_id": eid, "logged": str(_day().date()), "game_date": min(l["game_date"] for l in legs),
           "n": n, "type": entry_type, "stake": f"{float(stake or 0):g}", "payout": f"{pay or 0:g}",
           "legs": ";".join(ids), "status": "pending", "returned": "", "profit": ""}
    ents = pd.concat([ents, pd.DataFrame([{k: str(v) for k, v in row.items()}])], ignore_index=True)
    save_entries(ents)
    msg = (f"✅ Entry #{eid} saved: {n}-leg {entry_type}, ${float(stake or 0):g} to win "
           f"{f'{float(pay):.2f}' if pay else '?'}x "
           f"(legs #{', #'.join(ids)})")
    msg += "".join(f"\n⚠️ {w}" for w in entry_warnings(n, entry_type, stake, pay))
    return msg, eid, new_ids


def entry_warnings(n, entry_type, stake, pay):
    """Heads-ups for an entry: payout cut below the standard one, a stake that's a big piece of the
    bankroll, a long power play."""
    out = []
    std = POWER_PAYOUTS.get(n) if entry_type == "power" else None
    if std and pay and float(pay) < std * REDUCED_PAY:
        need = (1 / float(pay)) ** (1 / n)
        out.append(f"This pays {float(pay):.2f}x — the standard {n}-pick power pays {std:g}x. At {float(pay):.2f}x "
                   f"every leg has to hit about {need:.0%} just to break even"
                   + (". Swap out the legs Underdog pays less for." if need > 0.65 else
                      " — fine if your legs are that strong."))
    bank = bankroll_now()
    if bank > 0 and float(stake or 0) > bank * 0.05:
        out.append(f"${float(stake):g} is {float(stake) / bank:.0%} of your ${bank:,.0f} bankroll — the plan is "
                   f"about {float(get_settings().get('slip_stake_pct') or SLIP_STAKE_PCT):g}% a slip, so a normal "
                   "losing streak can't sink you.")
    if entry_type == "power" and n >= 5 and float(stake or 0) > LOTTERY_STAKE:
        out.append(f"A {n}-pick power hits about 1 time in {round(1 / 0.57 ** n)} even when every pick is good — "
                   f"keep it to ${LOTTERY_STAKE:g}, like a lottery ticket.")
    return out


@_locked
def grade_entries():
    """Settle entries whose legs are all graded (pushes/voids drop a leg, like Underdog does)."""
    ents = load_entries()
    if ents.empty:
        return ""
    picks = load_picks().set_index("id")
    notes = []
    for idx in ents.index[ents["status"] == "pending"]:
        e = ents.loc[idx]
        ids = [i for i in str(e["legs"]).split(";") if i]
        res = [picks.loc[i, "result"] if i in picks.index else "" for i in ids]
        if any(r_ == "" for r_ in res):
            continue
        stake, n = float(e["stake"] or 0), int(e["n"])
        live = [r_ for r_ in res if r_ in ("WIN", "LOSS")]
        wins = live.count("WIN")
        n_eff = len(live)
        if n_eff < 2:
            mult = 1.0
        elif e["type"] == "flex":
            mult = FLEX_PAYOUTS.get(n_eff, {}).get(wins, 0.0)
            if n_eff == n and wins == n and float(e["payout"] or 0) > 0:
                mult = float(e["payout"])
        else:
            mult = (float(e["payout"]) if n_eff == n and float(e["payout"] or 0) > 0
                    else POWER_PAYOUTS.get(n_eff, 0.0)) if wins == n_eff else 0.0
        returned = stake * mult
        ents.loc[idx, "returned"] = f"{returned:.2f}"
        ents.loc[idx, "profit"] = f"{returned - stake:.2f}"
        ents.loc[idx, "status"] = "REFUND" if n_eff < 2 else "WON" if returned > stake else \
            "PARTIAL" if returned > 0 else "LOST"
        notes.append(f"Entry #{e['entry_id']} ({n}-leg {e['type']}): {wins}/{n_eff} hit → "
                     f"{ents.loc[idx, 'status']} {returned - stake:+.2f}")
    save_entries(ents)
    return "\n".join(notes)


def bankroll_now():
    """Starting bankroll from Settings plus profit from settled entries."""
    st = get_settings()
    start = float(st.get("bankroll") or 0)
    if start <= 0:
        return 0.0
    ents = load_entries()
    prof = pd.to_numeric(ents["profit"], errors="coerce").fillna(0).sum() if len(ents) else 0.0
    return float(start + prof)


def today_result():
    """Profit/loss from entries settled for today's games (for the daily loss limit)."""
    ents = load_entries()
    if ents.empty:
        return 0.0
    today = str(_day().date())
    mine = ents[(ents["game_date"] == today) | (ents["logged"] == today)]
    return float(pd.to_numeric(mine["profit"], errors="coerce").fillna(0).sum())


def loss_limit_warning():
    lim = float(get_settings().get("daily_loss_limit") or 0)
    res = today_result()
    if lim > 0 and res <= -lim:
        return (f"🛑 You're down ${-res:.2f} today — past your ${lim:.0f} daily limit. "
                "Good time to stop for today; the picks will still be here tomorrow.")
    return ""


def learn_calibration(df=None, force=False):
    """Retune how much to trust the model from graded picks (30+ of a kind).
    Props and game picks are tuned separately — they're different models.
    Runs ONCE a day: a scan at 4 PM and a pre-game check at 5 PM must use the same numbers,
    so results graded later in the day are learned from the next morning."""
    global CALIBRATION, CALIBRATION_TEAM
    today = str(_day().date())
    saved = get_settings().get("learned") or {}
    if not force and saved.get("date") == today and saved.get("gen") == MODEL_GEN:
        CALIBRATION = float(saved.get("prop", CALIBRATION))
        CALIBRATION_TEAM = float(saved.get("team", CALIBRATION_TEAM))
        CAL_BY_STAT.clear()
        CAL_BY_STAT.update({k: float(v) for k, v in (saved.get("by_stat") or {}).items()})
        return ""
    df = load_picks() if df is None else df
    msgs = []
    try:   # every prop the app checked and graded (not just saved picks) — a much bigger sample
        sh = load_graded_all()     # real checks + replays of past lines
        sh = sh[sh["result"].isin(["WIN", "LOSS"])].assign(kind="prop")
    except Exception:  # noqa: BLE001
        sh = pd.DataFrame()
    for kind in ("prop", "team"):
        g = df[(df["result"].isin(["WIN", "LOSS"])) & (df["kind"] == kind)].copy()
        if kind == "prop" and len(sh):
            g = pd.concat([g, sh[[c for c in sh.columns if c in ("kind", "player", "stat", "line", "pick",
                                                                  "game_date", "raw_prob", "result", "mv")]]],
                          ignore_index=True)
        g["raw"] = pd.to_numeric(g["raw_prob"], errors="coerce")
        g = g.dropna(subset=["raw"]).drop_duplicates(["kind", "player", "stat", "line", "pick", "game_date"],
                                                     keep="last")
        if len(g) < MIN_PICKS_TO_LEARN:
            continue
        # picks made with an older version of the math count less (OLD_GEN_WEIGHT) — this version's
        # chances are shaped differently, so its own graded picks take over as they come in
        gen_ = pd.to_numeric(g["mv"], errors="coerce").fillna(0).values if "mv" in g.columns else np.zeros(len(g))
        wt = np.where(gen_ >= MODEL_GEN, 1.0, OLD_GEN_WEIGHT)
        n_eff = float(wt.sum())
        y = (g["result"] == "WIN").astype(float).values
        raw = np.clip(g["raw"].values, 0.01, 0.99)
        best_k, best_ll = 0.9, np.inf
        for k in np.linspace(0.2, 1.2, 51):
            p = np.clip(0.5 + (raw - 0.5) * k, 0.01, 0.99)
            ll = -np.sum(wt * (y * np.log(p) + (1 - y) * np.log(1 - p))) / n_eff
            if ll < best_ll:
                best_k, best_ll = float(k), ll
        new = round((n_eff * best_k + 50 * 0.9) / (n_eff + 50), 2)   # a short streak can't swing it hard
        old = CALIBRATION if kind == "prop" else CALIBRATION_TEAM
        if kind == "prop":
            CALIBRATION = new
        else:
            CALIBRATION_TEAM = new
        msgs.append(f"🎯 {'Props' if kind == 'prop' else 'Game picks'}: learned from {len(g)} graded — "
                    f"confidence {old:.2f} → {new:.2f}"
                    + (" (was overconfident, now more careful)" if new < old else
                       " (was too cautious, now trusts itself more)" if new > old else ""))
        if kind == "prop" and "stat" in g.columns:
            # each KIND of stat gets its own confidence once it has enough graded props —
            # streaky ones (3-pointers) get pulled in harder than steady ones (points)
            g["grp"] = g["stat"].map(stat_group)
            g["wt"] = wt
            parts = []
            for grp_name, sub in g.groupby("grp"):
                if len(sub) < CAL_GROUP_MIN:
                    continue
                y_ = (sub["result"] == "WIN").astype(float).values
                r_ = np.clip(sub["raw"].values, 0.01, 0.99)
                w_ = sub["wt"].values
                ne_ = float(w_.sum())
                bk, bl = new, np.inf
                for k in np.linspace(0.1, 1.2, 45):
                    p_ = np.clip(0.5 + (r_ - 0.5) * k, 0.01, 0.99)
                    ll = -np.sum(w_ * (y_ * np.log(p_) + (1 - y_) * np.log(1 - p_))) / ne_
                    if ll < bl:
                        bk, bl = float(k), ll
                kg = round((ne_ * bk + CAL_GROUP_SHRINK * new) / (ne_ + CAL_GROUP_SHRINK), 2)
                CAL_BY_STAT[grp_name] = kg
                hit = float(y_.mean())
                parts.append(f"{grp_name} {kg:.2f} ({hit:.0%} of {len(sub)})")
            if parts:
                msgs.append("   by kind of stat: " + " · ".join(parts))
    try:   # freeze today's numbers so every check today uses the same ones
        save_settings(learned={"date": str(_day().date()), "gen": MODEL_GEN, "prop": CALIBRATION,
                               "team": CALIBRATION_TEAM, "by_stat": dict(CAL_BY_STAT)})
    except Exception:  # noqa: BLE001
        pass
    return "\n".join(msgs)


def _rate_line(label, grp, need=None):
    w, l_ = int((grp["result"] == "WIN").sum()), int((grp["result"] == "LOSS").sum())
    if w + l_ == 0:
        return None
    rate = w / (w + l_)
    flag = "" if need is None else ("  ✅" if rate >= need else "  ❌")
    return f"  {label:22s} {w:3d}-{l_:<3d} {rate:5.1%}{flag}"


FACTOR_NAMES = {"form": "Last-5 form", "season": "Season average", "hitrate": "Recent hit rate",
                "role": "Role / minutes trend", "homeaway": "Home/road split", "matchup": "Matchup defense",
                "pace": "Game pace", "h2h": "History vs opponent", "rest": "Back-to-back",
                "opp_rest": "Opponent back-to-back", "opp_injuries": "Opponent injuries",
                "teammates": "Teammates out", "vegas": "Vegas team total", "blowout": "Blowout risk",
                "script": "Game script", "weather": "Weather", "altitude": "Altitude",
                "health": "His injury", "model": "Model projection", "starter": "Starter/bench change",
                "lineup": "Teammates in/out", "linejump": "Line jump", "selfcorrect": "Self-correction",
                "market": "Sportsbooks"}


def factor_stats(df=None):
    """For each factor: hit rate when it agreed with the pick vs when it disagreed."""
    df = load_picks() if df is None else df
    g = df[(df["kind"] == "prop") & df["result"].isin(["WIN", "LOSS"]) & (df["factors"].astype(str) != "")]
    rows = []
    for key, name in FACTOR_NAMES.items():
        agree = g[g["factors"].str.contains(rf"(?:^|;){key}\+", regex=True)]
        disagree = g[g["factors"].str.contains(rf"(?:^|;){key}-", regex=True)]
        if len(agree) + len(disagree) < 5:
            continue
        rows.append({"factor": name, "agree_n": len(agree),
                     "agree_hit": (agree["result"] == "WIN").mean() if len(agree) else np.nan,
                     "against_n": len(disagree),
                     "against_hit": (disagree["result"] == "WIN").mean() if len(disagree) else np.nan})
    return pd.DataFrame(rows)


def tracker_report():
    df = load_picks()
    if df.empty:
        return "No picks saved yet. Analyze a pick or run Best bets, then save."
    df["p"] = pd.to_numeric(df["prob"], errors="coerce")
    pend = df[df["result"].astype(str).str.strip() == ""]
    g = df[df["result"].isin(["WIN", "LOSS"])].copy()
    need = BREAK_EVEN["2-pick power"]
    out = [f"Saved picks: {len(df)}   graded: {len(g)}   pending: {len(pend)}   "
           f"pushes/voids: {df['result'].isin(['PUSH', 'VOID']).sum()}",
           f"(props need {need:.1%} per leg for a 2-pick power play; game picks need 52.4% at -110)"]
    if len(g):
        out.append("\nWHO PICKED IT")
        for src, label in (("me", "Your picks"), ("model", "Model's daily picks")):
            line_ = _rate_line(label, g[g["source"] == src], need)
            if line_:
                out.append(line_)
        out.append("\nPROPS vs GAME PICKS")
        for (kind, market), grp in g.groupby(["kind", g["stat"].where(g["kind"] == "team", "props")]):
            line_ = _rate_line(f"{kind} {market}".replace("prop props", "player props"), grp,
                               need if kind == "prop" else 0.524)
            if line_:
                out.append(line_)
        out.append("\nBY SPORT")
        out += [x for sp, grp in g.groupby("sport") if (x := _rate_line(sp, grp))]
        props = g[g["kind"] == "prop"]
        if len(props):
            out.append("\nBY STAT (props)")
            for st, grp in sorted(props.groupby("stat"), key=lambda kv: -len(kv[1]))[:10]:
                out.append(_rate_line(st, grp, need))
            out.append("\nOVER vs UNDER (props)")
            out += [x for pk, grp in props.groupby("pick") if (x := _rate_line(pk, grp, need))]
        g["bucket"] = pd.cut(g["p"], [0, 0.55, 0.60, 0.65, 0.70, 1.0],
                             labels=["<55%", "55-60%", "60-65%", "65-70%", "70%+"])
        out.append("\nDOES CONFIDENCE MEAN ANYTHING?  (model said → actually hit)")
        for b, grp in g.groupby("bucket", observed=True):
            out.append(f"  {str(b):7s} said {grp['p'].mean():.0%} → hit {(grp['result'] == 'WIN').mean():.0%}"
                       f"   ({len(grp)} picks)")
        if len(g) < 100:
            out.append(f"\n(Only {len(g)} graded — records under ~100 picks are mostly luck either way.)")
    fs = factor_stats(df)
    if len(fs):
        out.append("\nWHICH FACTORS ACTUALLY WORK  (hit rate when the factor agreed with your pick / disagreed)")
        for r in fs.itertuples():
            a = f"{r.agree_hit:.0%} ({r.agree_n})" if r.agree_n else "—"
            d = f"{r.against_hit:.0%} ({r.against_n})" if r.against_n else "—"
            out.append(f"  {r.factor:22s} agreed {a:12s} against {d}")
    ents = load_entries()
    if len(ents):
        done = ents[ents["status"].isin(["WON", "LOST", "PARTIAL", "REFUND"])]
        stake = pd.to_numeric(done["stake"], errors="coerce").fillna(0)
        profit = pd.to_numeric(done["profit"], errors="coerce").fillna(0)
        out.append(f"\nUNDERDOG ENTRIES: {len(ents)} saved, {len(done)} settled, "
                   f"{(ents['status'] == 'pending').sum()} pending")
        if len(done):
            out.append(f"  Won {(done['status'] == 'WON').sum()}  ·  partial {(done['status'] == 'PARTIAL').sum()}"
                       f"  ·  lost {(done['status'] == 'LOST').sum()}")
            out.append(f"  Staked ${stake.sum():.2f}  ·  profit ${profit.sum():+.2f}"
                       + (f"  ·  ROI {profit.sum() / stake.sum():+.1%}" if stake.sum() > 0 else ""))
            for (n, t), grp in done.groupby(["n", "type"]):
                st_ = pd.to_numeric(grp["stake"], errors="coerce").fillna(0).sum()
                pr_ = pd.to_numeric(grp["profit"], errors="coerce").fillna(0).sum()
                out.append(f"  {n}-leg {t:5s}  {len(grp):3d} entries  {(grp['status'] == 'WON').sum():3d} won"
                           f"   profit ${pr_:+.2f}" + (f" ({pr_ / st_:+.0%})" if st_ else ""))
    if bankroll_now() > 0:
        out.append(f"\nBankroll now: ${bankroll_now():,.2f}   (today {today_result():+.2f})")
    out.append(f"\nConfidence: props {CALIBRATION:.2f}, game picks {CALIBRATION_TEAM:.2f}   ·   files in: {os.path.dirname(os.path.abspath(tracker_path()))}")
    return "\n".join(x for x in out if x is not None)


# ----- payouts (saved in the storage folder)

def _payouts_path():
    return os.path.join(os.path.dirname(os.path.abspath(tracker_path())), "payouts.json")


def payouts_text():
    return ", ".join(f"{n}:{POWER_PAYOUTS[n]:g}" for n in sorted(POWER_PAYOUTS))


def set_power_payouts(text, save=True):
    """'2:3, 3:6, 4:10, 5:20, 6:37.5' — whatever Underdog shows you."""
    global BREAK_EVEN
    new = {}
    for part in str(text).replace(";", ",").split(","):
        if ":" not in part:
            continue
        k, v = part.split(":", 1)
        try:
            n, mult = int(k.strip()), float(v.strip().rstrip("xX"))
        except ValueError:
            continue
        if 2 <= n <= MAX_LEGS and mult > 1:
            new[n] = mult
    if not new:
        return "Couldn't read that. Use legs:payout, like  2:3, 3:6, 6:37.5"
    POWER_PAYOUTS.clear()
    POWER_PAYOUTS.update(new)
    BREAK_EVEN = {f"{n}-pick power": (1 / p) ** (1 / n) for n, p in POWER_PAYOUTS.items() if n <= 4}
    if save:
        with open(_payouts_path(), "w") as f:
            json.dump({str(k): v for k, v in POWER_PAYOUTS.items()}, f)
        _mark_dirty()
    return "✅ Payouts saved: " + payouts_text()


def _load_saved_payouts():
    for path in (_payouts_path(), "/content/drive/MyDrive/sports_edge_payouts.json"):
        try:
            with open(path) as f:
                saved = json.load(f)
            set_power_payouts(", ".join(f"{k}:{v}" for k, v in saved.items()), save=False)
            return
        except (OSError, ValueError):
            continue


def _maybe_mount_drive():
    """In Colab, connect Google Drive so everything survives between sessions."""
    try:
        from google.colab import drive  # noqa: F401
    except ImportError:
        return
    if os.path.isdir("/content/drive/MyDrive"):
        return
    try:
        print("Connecting Google Drive so your picks and downloaded games are kept "
              "(click Allow in the popup)...")
        drive.mount("/content/drive")
    except Exception:  # noqa: BLE001
        print("Drive not connected — everything saves for this session only. "
              "Use the Storage tab's backup before closing.")


try:
    learn_calibration()   # pick up what past results taught it
except Exception:  # noqa: BLE001
    pass


# ======================================================= SLIP LADDER =====
# From the bets you tick, build one 2-, 3-, 4-, 5- and 6-pick slip. The rules keep one bad
# game from sinking the whole night (Cavs–Bulls, Dec 3: seven legs, three slips, all gone):
#   * a game shows up in at most LADDER_GAME_CAP slips
#   * a pick CAN repeat in another slip, but it tries hard not to: every time a pick is already
#     used, that combo's score is multiplied by LADDER_REPEAT_PENALTY — so a repeat only wins when
#     the fresh options are clearly worse. Repeats are listed with a warning.
#   * inside a slip, two legs from the same game only when they help each other (a stack,
#     e.g. a team's spread + to win); otherwise one leg per game
#   * the strongest picks go in the smallest slips; each slip takes the combo with the best
#     chance of ALL its legs hitting
# If there aren't enough different games, the caps loosen one step at a time and the slip says so.
# The ladder is saved for the day so the pre-game check can re-check every leg and rebuild it.

LADDER_SIZES = (2, 3, 4, 5, 6)
LADDER_GAME_CAP = 2
LADDER_TEAM_CAP = 2       # a TEAM's players show up in at most this many slips — never loosened
LADDER_REPEAT_PENALTY = 0.60   # 0.60 = a repeated pick has to be ~65% likelier to hit to beat a fresh one
LADDER_POOL = 24          # the strongest ticked picks it considers
LADDER_SIMS = 20000
# ----- Smart slips (the default since 2026.12.06.11). On Dec 4-5 a 2-6 ladder that reused the same
# picks lost 9 of 10 entries: one missed leg sank four slips at once, and 5-6 leg power plays only
# hit 1 in 15-30 even when every pick is a good one. Smart slips instead:
#   * 3-pick power slips (6x needs 55% a leg — the best mix of edge and how often it cashes)
#   * every pick, player, team and game in ONE slip only — a miss costs one slip, never several
#   * a 2-pick slip only when both legs are 60%+ (3x needs 57.7% a leg)
#   * a leg Underdog pays less for (×0.68 etc.) only goes in if its chance × that cut still clears
#     55% — on Dec 4 a 2-pick paid 1.55x, which needs ~80% a leg
#   * kinds of pick the app switched off (losing) left out, not just flagged
#   * flat stakes: SLIP_STAKE_PCT of your bankroll per slip; an optional $1 6-pick "lottery"
SMART_SIZE = 3
SMART_PAIR_MIN = 0.60          # both legs of a 2-pick slip need this chance
SMART_MAX_SLIPS = 3            # slips a day (setting: max_slips)
SLIP_STAKE_PCT = 2.5           # % of bankroll per slip (setting: slip_stake_pct)
LOTTERY_STAKE = 1.0
REDUCED_PAY = 0.95             # a payout under this share of the standard one gets a warning when you save it
SMART_LEG_MIN = (1 / POWER_PAYOUTS[SMART_SIZE]) ** (1 / SMART_SIZE)   # 55.0%: chance × payout cut, per leg

_STAT_WORDS = {"PTS": "Points", "REB": "Rebounds", "AST": "Assists", "3PM": "3-Pointers Made",
               "PRA": "Pts + Rebs + Asts", "PR": "Points + Rebounds", "PA": "Points + Assists",
               "RA": "Rebounds + Assists", "STL": "Steals", "BLK": "Blocks", "TOV": "Turnovers",
               "STOCKS": "Blocks + Steals", "PASS_YDS": "Passing Yards", "PASS_TD": "Passing TDs",
               "PASS_ATT": "Passing Attempts", "COMP": "Completions", "INT": "Interceptions",
               "RUSH_YDS": "Rushing Yards", "RUSH_ATT": "Rushing Attempts", "REC_YDS": "Receiving Yards",
               "REC": "Receptions", "RUSH_REC_YDS": "Rush + Rec Yards", "PASS_RUSH_YDS": "Pass + Rush Yards"}


def team_leg(sport, ga, bet):
    """A game pick (spread / to win / total) shaped like a prop leg so it can go in a slip."""
    g = ga["game"]
    gday = pd.Timestamp(g["date"]).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize()
    return {"kind": "team", "sport": sport, "player": f"{ga['away']} @ {ga['home']}", "stat": bet["market"],
            "line": float(bet["line"]), "pick": bet["pick"], "prob": float(bet["prob"]), "mult": 1.0,
            "label": bet["label"], "game_id": str(g["id"]), "game_date": str(gday.date()),
            "game_start": str(g.get("date") or ""), "my_team": bet["pick"] if bet["market"] != "TOTAL" else "",
            "team": ga["home"], "opponent": ga["away"], "status": "",
            "projection": float(ga["model"]["margin"] if bet["market"] != "TOTAL" else ga["model"]["total"]),
            "agree": sum(1 for t, _ in ga["reasons"] if t == bet["pick"])}


def _leg_key(l):
    return "|".join(str(x) for x in (l.get("kind", "prop"), l["sport"], l["player"], l["stat"],
                                     f"{float(l['line']):g}", l["pick"], l.get("game_date", "")))


def _leg_text(l):
    """How the leg reads on Underdog (prop lines also paste straight into 'Add a ticket')."""
    if l.get("kind") == "team":
        if l["stat"] == "ML":
            return f"{l['pick']} to win — {l['player']}"
        if l["stat"] == "SPREAD":
            return f"{l['pick']} {float(l['line']):+g} spread — {l['player']}"
        return f"{'Over' if l['pick'] == 'OVER' else 'Under'} {float(l['line']):g} total points — {l['player']}"
    side = "Higher" if l["pick"] == "OVER" else "Lower"
    return f"{l['player']} {side} {float(l['line']):g} {_STAT_WORDS.get(l['stat'], l['stat'])}"


def _leg_game(l):
    """Readable name of the game a leg belongs to."""
    if l.get("kind") == "team":
        return l["player"]
    me, op = str(l.get("my_team") or "").upper(), str(l.get("opponent") or "").upper()
    if me and op and op != "NONE":
        return f"{me} vs {op}" if l.get("home") else f"{me} @ {op}"
    return me or l["player"]


def _compact_leg(l):
    """What the ladder file keeps of a leg (enough to save it, or re-check it before games)."""
    keep = ("kind", "sport", "player", "stat", "line", "pick", "prob", "raw_prob", "mult", "label", "game_id",
            "game_date", "game_start", "my_team", "team", "opponent", "home", "status", "projection", "agree",
            "against")
    out = {}
    for k in keep:
        v = l.get(k)
        if v is None:
            continue
        if isinstance(v, (np.floating, np.integer)):
            v = v.item()
        if isinstance(v, float) and math.isnan(v):
            continue
        out[k] = v
    out["key"] = _leg_key(l)
    return out


def build_ladder(legs, sizes=LADDER_SIZES, game_cap=None, plan=None):
    """Slips from your picks. plan "smart" (default): 3-pick slips with no pick, player, team or game
    in more than one — see SMART_SIZE. plan "ladder": the old one slip of each size 2-6.
    Returns a dict with slips, game use and notes."""
    st = get_settings()
    plan = plan or st.get("slip_plan") or "smart"
    if plan == "smart":
        return build_smart(legs)
    game_cap = int(game_cap or st.get("ladder_game_cap") or LADDER_GAME_CAP)
    notes, seen, pool = [], set(), []
    for l in sorted([l for l in legs if l and not l.get("skip")], key=lambda l: -float(l["prob"])):
        k = _leg_key(l)
        if k in seen:
            continue
        seen.add(k)
        if _started(l.get("game_start")):
            notes.append(f"Left out {_leg_text(l)} — that game already started.")
            continue
        pool.append(l)
    bad = [l for l in pool if l.get("kind") != "team" and category_off(l["sport"], l["stat"], l["pick"])]
    if bad:
        notes.append("Heads-up: " + "; ".join(f"{_leg_text(l)} — {category_off(l['sport'], l['stat'], l['pick'])}"
                                              for l in bad[:4]))
    if len(pool) > LADDER_POOL:
        notes.append(f"Used your {LADDER_POOL} strongest picks; the other {len(pool) - LADDER_POOL} "
                     "weren't needed.")
        pool = pool[:LADDER_POOL]
    res = {"slips": [], "notes": notes, "pool": pool, "game_cap": game_cap,
           "built": str(pd.Timestamp.now(tz="America/Chicago").strftime("%-I:%M %p CT"))}
    if len(pool) < 2:
        notes.append("Tick at least 2 bets to build slips.")
        return res
    L = len(pool)
    hits, links = joint_hits(pool, n=LADDER_SIMS)
    rho = {}
    for i, j, r_, how in links:
        rho[(i, j)] = rho[(j, i)] = (r_, how)
    gid = [str(l.get("game_id") or f"solo{i}") for i, l in enumerate(pool)]
    who = [("t", gid[i], l["stat"]) if l.get("kind") == "team" else ("p", l["sport"], l["player"])
           for i, l in enumerate(pool)]
    # the TEAM each leg rides on: one bad night for a team (or one game the model misread) sinks
    # every leg on it — so teams are spread out across slips, not just games
    tm = [frozenset({f"{l['sport']}:{str(l.get('team') or '').upper()}", f"{l['sport']}:{str(l.get('opponent') or '').upper()}"})
          if l.get("kind") == "team" else frozenset({f"{l['sport']}:{str(l.get('my_team') or l.get('team') or gid[i]).upper()}"})
          for i, l in enumerate(pool)]
    probs = np.array([float(l["prob"]) for l in pool])

    def ok(idx):
        if len({who[i] for i in idx}) < len(idx):
            return False
        by_g = {}
        for i in idx:
            by_g.setdefault(gid[i], []).append(i)
        pairs = 0
        for grp in by_g.values():
            if len(grp) > 2:
                return False
            if len(grp) == 2:
                if rho.get((grp[0], grp[1]), (0, ""))[0] < STACK_MIN:
                    return False      # same game but they don't help each other → one leg per game
                pairs += 1
        if pairs > 1:
            return False              # at most one same-game pair (a stack) in a slip
        seen_t = set()
        for i in idx:                 # one leg per team, except the stack pair above
            if tm[i] & seen_t and not any(gid[i] == gid[j] for j in idx if j != i):
                return False
            seen_t |= tm[i]
        return True

    def linked(idx):
        return any((a, b) in rho for a, b in itertools.combinations(idx, 2))

    def chance(idx):
        if linked(idx):
            return float(hits[:, list(idx)].all(axis=1).mean())
        return float(np.prod(probs[list(idx)]))

    use_pick, use_game, use_team = [0] * L, {}, {}
    team_cap = int(st.get("ladder_team_cap") or LADDER_TEAM_CAP)
    for n in sizes:
        if n > L:
            notes.append(f"No {n}-pick slip — you ticked {L} bet(s). Tick more to fill it.")
            continue
        gc, best = game_cap, None
        # hard limits: a game in at most `game_cap` slips, a team in at most `team_cap` slips.
        # If that can't fill a slip, it's left out (and you're told) — never quietly loosened.
        elig = [i for i in range(L) if use_game.get(gid[i], 0) < gc
                and all(use_team.get(t_, 0) < team_cap for t_ in tm[i])]
        elig = sorted(elig, key=lambda i: -probs[i])[:16]     # keep the search quick
        for combo in itertools.combinations(elig, n):
            if not ok(combo):
                continue
            score = chance(combo) * LADDER_REPEAT_PENALTY ** sum(use_pick[i] for i in combo)
            if best is None or score > best[0]:
                best = (score, combo)
        if not best:
            notes.append(f"Couldn't build a {n}-pick slip without putting the same team or game in too many "
                         "slips — tick picks from more teams to fill it.")
            continue
        combo = list(best[1])
        for i in combo:
            use_pick[i] += 1
        for g_ in {gid[i] for i in combo}:
            use_game[g_] = use_game.get(g_, 0) + 1
        for t_ in set().union(*[tm[i] for i in combo]):
            use_team[t_] = use_team.get(t_, 0) + 1
        loosened = []
        res["slips"].append(_slip_info(pool, combo, hits, rho, loosened))
    res["games"] = sorted(((_leg_game(pool[next(i for i in range(L) if gid[i] == g_)]), c)
                           for g_, c in use_game.items()), key=lambda x: -x[1])
    res["repeats"] = [(_leg_text(pool[i]), use_pick[i]) for i in range(L) if use_pick[i] > 1]
    if res["slips"] and bankroll_now() <= 0:
        notes.append("Set your bankroll in Settings to get a suggested stake on each slip.")
    _LAST["ladder"] = res
    return res


def _slip_stake(lottery=False):
    """Flat stake for one slip: SLIP_STAKE_PCT of the bankroll (min $1), $1 for the lottery slip.
    (dollars, share of bankroll) or None when no bankroll is set."""
    if lottery:
        bank = bankroll_now()
        return LOTTERY_STAKE, (LOTTERY_STAKE / bank if bank > 0 else 0.0)
    bank = bankroll_now()
    if bank <= 0:
        return None
    pct = float(get_settings().get("slip_stake_pct") or SLIP_STAKE_PCT) / 100
    return max(1.0, round(bank * pct, 2)), pct


def build_smart(legs):
    """Smart slips: as many 3-pick power slips as the picks allow (up to max_slips), every pick /
    player / team / game used in one slip only, strongest picks first; then one 2-pick slip if two
    60%+ picks are left; then, if turned on, a $1 6-pick lottery slip."""
    st = get_settings()
    max_slips = int(st.get("max_slips") or SMART_MAX_SLIPS)
    notes, seen, pool, dropped = [], set(), [], []
    for l in sorted([l for l in legs if l and not l.get("skip")], key=lambda l: -float(l["prob"])):
        k = _leg_key(l)
        if k in seen:
            continue
        seen.add(k)
        if _started(l.get("game_start")):
            notes.append(f"Left out {_leg_text(l)} — that game already started.")
            continue
        mult = float(l.get("mult", 1) or 1)
        if float(l["prob"]) * mult < SMART_LEG_MIN:
            dropped.append(f"{_leg_text(l)} ({float(l['prob']):.0%} but pays ×{mult:.2f} → counts as "
                           f"{float(l['prob']) * mult:.0%})")
            continue
        why = category_off(l["sport"], l["stat"], l["pick"]) if l.get("kind") != "team" else None
        if why:
            notes.append(f"Left out {_leg_text(l)} — {why}.")
            continue
        pool.append(l)
    if dropped:
        notes.append(f"Left out {len(dropped)} leg(s) Underdog pays less for — after the cut they count as under "
                     f"{SMART_LEG_MIN:.0%}, so they drag the slip's payout below what it needs: " + "; ".join(dropped[:5])
                     + (" …" if len(dropped) > 5 else ""))
    pool = pool[:LADDER_POOL]
    res = {"slips": [], "notes": notes, "pool": pool, "game_cap": 1, "plan": "smart",
           "built": str(pd.Timestamp.now(tz="America/Chicago").strftime("%-I:%M %p CT"))}
    if len(pool) < 2:
        notes.append("Tick at least 3 bets (from different games) to build slips.")
        return res
    L = len(pool)
    hits, links = joint_hits(pool, n=LADDER_SIMS)
    rho = {}
    for i, j, r_, how in links:
        rho[(i, j)] = rho[(j, i)] = (r_, how)
    gid = [str(l.get("game_id") or f"solo{i}") for i, l in enumerate(pool)]
    who = [("t", gid[i], l["stat"]) if l.get("kind") == "team" else ("p", l["sport"], l["player"])
           for i, l in enumerate(pool)]
    tm = [frozenset({f"{l['sport']}:{str(l.get('team') or '').upper()}", f"{l['sport']}:{str(l.get('opponent') or '').upper()}"})
          if l.get("kind") == "team" else frozenset({f"{l['sport']}:{str(l.get('my_team') or l.get('team') or gid[i]).upper()}"})
          for i, l in enumerate(pool)]
    probs = np.array([float(l["prob"]) for l in pool])
    mults = np.array([float(l.get("mult", 1) or 1) for l in pool])
    used, used_g, used_t, used_w = set(), set(), set(), set()

    def ok(idx):
        if len({who[i] for i in idx}) < len(idx):
            return False
        by_g = {}
        for i in idx:
            by_g.setdefault(gid[i], []).append(i)
        pairs = 0
        for grp in by_g.values():
            if len(grp) > 2:
                return False
            if len(grp) == 2:
                if rho.get((grp[0], grp[1]), (0, ""))[0] < STACK_MIN:
                    return False
                pairs += 1
        if pairs > 1:
            return False
        seen_t = set()
        for i in idx:
            if tm[i] & seen_t and not any(gid[i] == gid[j] for j in idx if j != i):
                return False
            seen_t |= tm[i]
        return True

    def chance(idx):
        if any((a, b) in rho for a, b in itertools.combinations(idx, 2)):
            return float(hits[:, list(idx)].all(axis=1).mean())
        return float(np.prod(probs[list(idx)]))

    def free(i):
        return i not in used and gid[i] not in used_g and not (tm[i] & used_t) and who[i] not in used_w

    def take(combo):
        for i in combo:
            used.add(i)
            used_g.add(gid[i])
            used_t.update(tm[i])
            used_w.add(who[i])

    def best_combo(n, need_each=0.0):
        elig = sorted([i for i in range(L) if free(i) and probs[i] >= need_each],
                      key=lambda i: -probs[i] * mults[i])[:14]
        best = None
        for combo in itertools.combinations(elig, n):
            if not ok(combo):
                continue
            ev = chance(combo) * POWER_PAYOUTS[n] * float(np.prod(mults[list(combo)]))
            if ev <= 1:                               # doesn't pay for itself at Underdog's real payout
                continue
            if best is None or ev > best[0]:
                best = (ev, combo)
        return best

    # 3-pick slips, strongest first, until the picks or max_slips run out
    while len(res["slips"]) < max_slips:
        b = best_combo(SMART_SIZE)
        if not b:
            break
        take(b[1])
        res["slips"].append(_slip_info(pool, list(b[1]), hits, rho))
    # one 2-pick slip from two 60%+ picks that are left
    if len(res["slips"]) < max_slips:
        b = best_combo(2, SMART_PAIR_MIN)
        if b:
            take(b[1])
            res["slips"].append(_slip_info(pool, list(b[1]), hits, rho))
    if not res["slips"]:
        notes.append("Couldn't make a 3-pick slip that pays for itself from picks in different games — "
                     "tick more bets from other games (each slip needs about 55%+ a leg).")
    left = [pool[i] for i in range(L) if i not in used]
    if res["slips"] and left:
        notes.append(f"{len(left)} pick(s) weren't used — each game/team/player goes in one slip only, "
                     "so one bad game can sink just one slip.")
    # optional $1 lottery: the 6 strongest picks from different games (repeats allowed — it's $1)
    if st.get("lottery") and L >= 6:
        elig = sorted(range(L), key=lambda i: -probs[i])[:12]
        best = None
        for combo in itertools.combinations(elig, 6):
            if not ok(combo) or len({gid[i] for i in combo}) < 5:
                continue
            c_ = chance(combo)
            if best is None or c_ > best[0]:
                best = (c_, combo)
                break                                 # sorted strongest-first: the first fit is near-best
        if best:
            s_ = _slip_info(pool, list(best[1]), hits, rho)
            s_["lottery"] = True
            res["slips"].append(s_)
            notes.append(f"🎰 Lottery slip added: 6 picks for ${LOTTERY_STAKE:g} — hits about 1 time in "
                         f"{max(1, round(1 / max(s_['p_all'], 1e-9)))}. It reuses your strongest picks, so treat "
                         "it as a ticket, not part of the plan.")
    for s_ in res["slips"]:
        s_["stake"] = _slip_stake(bool(s_.get("lottery")))
    if res["slips"] and bankroll_now() <= 0:
        notes.append(f"Set your bankroll in Settings to get the {float(st.get('slip_stake_pct') or SLIP_STAKE_PCT):g}% "
                     "stake on each slip.")
    gc = {}
    for s_ in res["slips"]:
        for g_ in {str(l.get("game_id") or l["player"]) for l in s_["legs"]}:
            gc[g_] = gc.get(g_, 0) + 1
    res["games"] = sorted(((_leg_game(next(l for s_ in res["slips"] for l in s_["legs"]
                                           if str(l.get("game_id") or l["player"]) == g_)), c)
                           for g_, c in gc.items()), key=lambda x: -x[1])
    res["repeats"] = []
    _LAST["ladder"] = res
    return res


def _slip_info(pool, combo, hits, rho, loosened=()):
    n = len(combo)
    legs = [pool[i] for i in combo]
    if any((a, b) in rho for a, b in itertools.combinations(combo, 2)):
        dist = _dist_from_hits(hits, combo)
    else:
        dist = _hit_distribution([float(l["prob"]) for l in legs])
    p_all = float(dist[n])
    boost = float(np.prod([float(l.get("mult", 1) or 1) for l in legs]))
    pay = POWER_PAYOUTS.get(n, 0) * boost
    ev = p_all * pay - 1
    kelly = max(0.0, (p_all * pay - 1) / (pay - 1)) if pay > 1 else 0.0
    stake = suggest_stake(kelly) if ev > 0 else None
    stacks = []
    for a, b in itertools.combinations(combo, 2):
        if (a, b) not in rho:
            continue
        txt = f"{_leg_text(pool[a])} + {_leg_text(pool[b])} ({rho[(a, b)][1]})"
        if pool[a].get("kind") == "team" and pool[b].get("kind") == "team":
            txt += (" — Underdog usually pays less when you pair these, so check that its payout beats the "
                    "'worth it' number above")
        stacks.append(txt)
    return {"n": n, "legs": legs, "p_all": p_all, "miss1": float(dist[n - 1]) if n >= 2 else None,
            "pay": pay, "ev": ev, "fair": (1 / p_all) if p_all > 0 else float("inf"), "stake": stake,
            "stacks": stacks, "loosened": list(loosened),
            "games": len({str(l.get("game_id") or l["player"]) for l in legs})}


def ladder_text(res):
    """Plain text of the slips — easy to read off while building them on Underdog."""
    if not res or not res.get("slips"):
        return ""
    out = []
    for s in res["slips"]:
        stake = f" · stake ${s['stake'][0]:g}" if s.get("stake") else ""
        out.append(f"{'LOTTERY ' if s.get('lottery') else ''}{s['n']}-PICK  (all hit {s['p_all']:.0%} · pays "
                   f"{s['pay']:.2f}x · needs {s['fair']:.1f}x+{stake})")
        out += [f"  {_leg_text(l)}  — {float(l['prob']):.0%}"
                + (f" (pays ×{float(l.get('mult', 1) or 1):.2f})" if abs(float(l.get('mult', 1) or 1) - 1) > 0.001 else "")
                for l in s["legs"]]
        out.append("")
    return "\n".join(out).strip()


LADDER_FILES = {"day": "ladder_day.json", "night": "ladder_night.json", "all": "ladder.json"}


def ladder_slot(legs):
    """'day' / 'night' if every pick is in that window, else 'all'. Day slips and night slips are
    kept apart, so saving tonight's slips never replaces this afternoon's."""
    sl = {_slot(l.get("game_start")) for l in legs or []} - {""}
    return sl.pop() if len(sl) == 1 else "all"


def _ladder_file(res_or_slot):
    sl = res_or_slot if isinstance(res_or_slot, str) else \
        (res_or_slot.get("slot") or ladder_slot(res_or_slot.get("pool") or []))
    return LADDER_FILES.get(sl, "ladder.json")


def save_ladder_store(res, entry_ids=None, new_pick_ids=None, keep_entries=False):
    """Remember today's ladder (its picks and slips) so the pre-game check can rebuild it."""
    if not res or not res.get("slips"):
        return
    res.setdefault("slot", ladder_slot(res.get("pool") or []))
    old = _load_store(_ladder_file(res), {})
    day = min(l["game_date"] for s in res["slips"] for l in s["legs"])
    obj = {"date": day, "built": res.get("built", ""), "game_cap": res["game_cap"],
           "legs": [_compact_leg(l) for l in res["pool"]],
           "slips": [[_leg_key(l) for l in s["legs"]] for s in res["slips"]],
           "entry_ids": [], "new_pick_ids": [], "slot": res["slot"]}
    if keep_entries and old.get("date") == day:
        obj["entry_ids"], obj["new_pick_ids"] = old.get("entry_ids", []), old.get("new_pick_ids", [])
    if entry_ids is not None:
        obj["entry_ids"], obj["new_pick_ids"] = list(entry_ids), list(new_pick_ids or [])
    _save_store(_ladder_file(res), obj)


@_locked
def _drop_entries(eids, pick_ids):
    """Remove still-pending entries (and only the picks they created that nothing else uses)."""
    eids = {str(e) for e in eids}
    ents = load_entries()
    drop = ents[ents["entry_id"].astype(str).isin(eids) & (ents["status"] == "pending")]
    if drop.empty:
        return []
    keep = ents.drop(drop.index)
    still = {i for x in keep["legs"] for i in str(x).split(";") if i}
    gone = {str(i) for i in pick_ids} - still
    df = load_picks()
    mask = df["id"].astype(str).isin(gone) & (df["result"].astype(str).str.strip() == "") & (df["source"] == "me")
    save_picks(df[~mask])
    save_entries(keep)
    return list(drop["entry_id"].astype(str))


def save_ladder(res, stake=10.0, replace=True, use_suggested=False):
    """Save every slip as an Underdog entry (power). replace=True swaps out the ladder you saved
    earlier today, if those slips are still pending."""
    if not res or not res.get("slips"):
        return "Build your slips first."
    msgs = []
    res.setdefault("slot", ladder_slot(res.get("pool") or []))
    old = _load_store(_ladder_file(res), {})
    day = min(l["game_date"] for s in res["slips"] for l in s["legs"])
    what = {"day": "day", "night": "night"}.get(res["slot"], "")
    if replace and old.get("date") == day and old.get("entry_ids"):
        gone = _drop_entries(old["entry_ids"], old.get("new_pick_ids", []))
        if gone:
            msgs.append(f"Replaced your earlier {what + ' ' if what else ''}slips (entries #{', #'.join(gone)})."
                        + (" Your other slips weren't touched." if what else ""))
    eids, new_ids = [], []
    for s in res["slips"]:
        amt = float(stake or 0)
        if use_suggested:
            amt = s["stake"][0] if s.get("stake") else 0.0
        if s.get("lottery"):
            amt = LOTTERY_STAKE
        msg, eid, nids = _log_entry(s["legs"], "power", amt, s["pay"] or None)
        msgs.append(msg)
        if eid is not None:
            eids.append(str(eid))
            new_ids += nids
    save_ladder_store(res, eids, new_ids)
    save_settings(ladder_stake=float(stake or 0))
    extra = [f"⚠️ {w}" for w in exposure_warnings(day)]
    tw = tilt_warning()
    return "\n\n".join(msgs + extra + ([tw] if tw else []))


def rebuild_ladder(date=None, progress=None, slot="all"):
    """Pre-game: re-check every pick in today's saved ladder (injuries, the model changing its
    mind, games that started) and build the slips again. Returns (result, changes) or (None, why).
    slot: which ladder — 'day', 'night' or 'all' (mixed)."""
    saved = _load_store(_ladder_file(slot), {})
    day = str(_day(date).date())
    if not saved.get("legs") or saved.get("date") != day:
        return None, "No slips built for today yet — build them from ⭐ Best bets first."
    changes, legs = [], []
    props = [l for l in saved["legs"] if l.get("kind") != "team"]
    teams = [l for l in saved["legs"] if l.get("kind") == "team"]

    def recheck(l):
        return analyze(l["sport"], l["player"], l["stat"], float(l["line"]), team=(l.get("team") or None),
                       game_date=l["game_date"], show_backtest=False, quiet=True)
    found = _parallel(recheck, props, workers=PROP_WORKERS) if props else []
    for l, r2 in zip(props, found):
        txt = _leg_text(l)
        if _started(l.get("game_start")):
            changes.append(("•", f"{txt}: game started — left out"))
            continue
        if isinstance(r2, Exception) or not isinstance(r2, dict):
            changes.append(("warn", f"{txt}: couldn't re-check ({str(r2)[:60]}) — kept the earlier numbers"))
            legs.append(l)
            continue
        p_now = r2["prob"] if r2["pick"] == l["pick"] else 1 - r2["prob"]
        if str(r2.get("status", "")).lower() in ("out", "doubtful") or r2.get("skip"):
            changes.append(("bad", f"{txt}: 🚨 {r2.get('verdict') or r2.get('status')} — taken out"))
            continue
        if r2["pick"] != l["pick"]:
            changes.append(("bad", f"{txt}: the model now leans the other way ({r2['prob']:.0%} {r2['pick']}) "
                                   "— taken out"))
            continue
        d = p_now - float(l["prob"])
        if abs(d) >= 0.03:
            changes.append(("good" if d > 0 else "warn", f"{txt}: chance {float(l['prob']):.0%} → {p_now:.0%}"))
        if r2.get("status") and r2["status"] != l.get("status", ""):
            changes.append(("warn", f"{txt}: now listed {str(r2['status']).upper()}"))
        legs.append(dict(r2, prob=p_now, pick=l["pick"], mult=l.get("mult", 1)))
    for l in teams:
        txt = _leg_text(l)
        if _started(l.get("game_start")):
            changes.append(("•", f"{txt}: game started — left out"))
            continue
        try:
            g = next((gg for ev in espn_scoreboard(l["sport"], pd.Timestamp(l["game_date"]))
                      for gg in [_parse_event(ev)] if gg and str(gg["id"]) == str(l["game_id"])), None)
            if g is not None and l["stat"] == "SPREAD" and not np.isnan(g["home_spread"]):
                cur = g["home_spread"] if l["pick"] == _short(g["home"]) else -g["home_spread"]
                if cur != float(l["line"]):
                    changes.append(("good" if cur > float(l["line"]) else "warn",
                                    f"{txt}: spread is now {cur:+g} — use whatever Underdog shows"))
            elif g is not None and l["stat"] == "TOTAL" and not np.isnan(g["total_line"]) \
                    and g["total_line"] != float(l["line"]):
                changes.append(("warn", f"{txt}: total is now {g['total_line']:g}"))
        except Exception:  # noqa: BLE001
            pass
        legs.append(l)
    res = build_ladder(legs, game_cap=saved.get("game_cap"))
    res["slot"] = saved.get("slot") or slot
    old_slips = {len(s): set(s) for s in saved.get("slips", [])}
    for s in res["slips"]:
        before = old_slips.get(s["n"])
        now = {_leg_key(l) for l in s["legs"]}
        s["new_keys"] = sorted(now - before) if before is not None else []
        if before is not None and now != before:
            changes.append(("warn", f"{s['n']}-pick slip changed: " + ", ".join(
                _leg_text(l) for l in s["legs"] if _leg_key(l) in s["new_keys"]) + " swapped in"))
    if not any(lv in ("bad", "warn") for lv, _ in changes):
        changes.append(("good", "Nothing that matters changed — your slips are the same."))
    res["rebuilt"] = True
    res["had_saved"] = bool(saved.get("entry_ids"))
    save_ladder_store(res, keep_entries=True)
    return res, changes


# ====================================================== PRE-GAME CHECK =====

def pregame_check(date=None):
    """Re-check your saved picks for a day (best ~1 hour before games): new injuries,
    the model changing its mind, and line moves since you saved them."""
    when = _day(date)
    df = load_picks()
    pend = df[(df["result"].astype(str).str.strip() == "") & (df["game_date"] == str(when.date()))
              & (df["source"] == "me") & ~df["sport"].isin(TEN_TOURS) & ~df["sport"].astype(str).str.startswith("SOC")]
    if pend.empty:
        print(f"No saved picks pending for {when.date()}.")
        return []
    if when >= _day():
        threading.Thread(target=snapshot_injuries, args=(list(pend["sport"].unique()), when), daemon=True).start()
    board = {}
    try:
        for b in underdog_board(None, when):
            board[(b["sport"], b["player"].lower(), b["stat"])] = b
    except RuntimeError:
        pass
    def check_one(r):
        row = {"id": r["id"], "label": f"{r['player']} {r['pick']} {r['line']} {r['stat']}", "flags": [],
               "level": "ok", "kind": r["kind"]}
        line = _num(r["line"])
        try:
            if r["kind"] == "team":
                g = None
                for ev in espn_scoreboard(r["sport"], when):
                    gg = _parse_event(ev)
                    if gg and gg["id"] == str(r["game_id"]):
                        g = gg
                if g is None:
                    row["flags"].append(("•", "couldn't find the game on today's board"))
                elif r["stat"] in ("SPREAD", "TOTAL"):
                    if r["stat"] == "SPREAD":
                        cur = g["home_spread"] if r["pick"] == _short(g["home"]) else -g["home_spread"]
                        better = cur < line
                    else:
                        cur = g["total_line"]
                        better = (cur > line) if r["pick"] == "OVER" else (cur < line)
                    if not np.isnan(cur) and cur != line:
                        row["flags"].append(("good" if better else "warn",
                                             f"line is now {cur:+g} (you have {line:+g}) — "
                                             + ("you got the better number" if better else "moved against you")))
            else:
                kw_ = dict(team=r["team"].strip() or None, game_date=str(when.date()), show_backtest=False, quiet=True)
                r2 = analyze(r["sport"], r["player"], r["stat"], float(line), **kw_)
                saved_tok = dict(t.split("=", 1) for t in str(r.get("factors", "")).split(";") if "=" in t)
                # use the same sportsbook odds the scan used (re-read from earlier today — no credits)
                if odds_key() and not (r2.get("market") or {}).get("n_books") and saved_tok.get("mkt") == "books":
                    try:
                        if fetch_book_props(r["sport"], r2.get("team_name"), r2["game_date"], [r["stat"]],
                                            cache_only=True) or market_view(r["sport"], r["player"], r["stat"], line,
                                                                            r2["spread"], r2.get("team_name")):
                            r2 = analyze(r["sport"], r["player"], r["stat"], float(line), **kw_)
                    except Exception:  # noqa: BLE001
                        pass
                p_now = r2["prob"] if r2["pick"] == r["pick"] else 1 - r2["prob"]
                p_then = _num(r["prob"])
                st_now, st_then = r2["status"], str(r.get("status", ""))
                if r2["status"].lower() in ("out", "doubtful") or r2.get("skip"):
                    row["flags"].append(("bad", f"🚨 {r2['verdict']}"))
                elif st_now and st_now != st_then:
                    row["flags"].append(("warn", f"now listed {st_now.upper()} (wasn't when you saved it)"))
                if r2["pick"] != r["pick"]:
                    row["flags"].append(("bad", f"model now leans {r2['pick']} ({r2['prob']:.0%})"))
                elif not np.isnan(p_then) and p_now - p_then <= -0.05:
                    row["flags"].append(("warn", f"chance dropped {p_then:.0%} → {p_now:.0%}"))
                elif not np.isnan(p_then) and p_now - p_then >= 0.05:
                    row["flags"].append(("good", f"chance rose {p_then:.0%} → {p_now:.0%}"))
                now_out = [d.split(":")[0].strip() for d in r2.get("tm_detail", [])]
                if "out" in saved_tok:
                    was_out = {x for x in saved_tok["out"].split("|") if x}
                    for nm_ in [x for x in now_out if x not in was_out]:
                        row["flags"].append(("warn", f"NEW: teammate {nm_} is out since you saved it "
                                                     "(the chance above already includes it)"))
                    if was_out & set(now_out):
                        row["flags"].append(("•", "already counted when you saved it: "
                                                  + ", ".join(sorted(was_out & set(now_out)))))
                elif now_out:   # picks saved before this was tracked
                    row["flags"].append(("•", "teammates out (likely already counted when you saved it): "
                                              + ", ".join(now_out)))
                mk_now = "books" if (r2.get("market") or {}).get("n_books") else "pp" if r2.get("market") else "none"
                if saved_tok.get("mkt") and saved_tok["mkt"] != mk_now and not np.isnan(p_then) \
                        and abs(p_now - p_then) >= 0.03:
                    row["flags"].append(("•", {"books": "saved with sportsbook odds", "pp": "saved with PrizePicks' line",
                                               "none": "saved without outside odds"}[saved_tok["mkt"]]
                                         + {"books": ", re-checked with sportsbook odds",
                                            "pp": ", re-checked with only PrizePicks' line",
                                            "none": ", re-checked without outside odds"}[mk_now]
                                         + " — part of why the chance moved"))
                b = board.get((r["sport"], r["player"].lower(), r["stat"]))
                if b and b["line"] != line:
                    better = (b["line"] > line) if r["pick"] == "OVER" else (b["line"] < line)
                    row["flags"].append(("good" if better else "warn",
                                         f"Underdog line now {b['line']:g} (you have {line:g}) — "
                                         + ("you got the better number" if better else "moved against you")))
                row["prob_now"] = p_now
        except Exception as err:  # noqa: BLE001
            row["flags"].append(("warn", f"couldn't re-check: {str(err)[:80]}"))
        levels = [lv for lv, _ in row["flags"]]
        row["level"] = "bad" if "bad" in levels else "warn" if "warn" in levels else "ok"
        return row
    # every pick at once (was one at a time) — results keep their order
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=PROP_WORKERS) as ex:
        out = list(ex.map(check_one, [r for _, r in pend.iterrows()]))
    for row in out:
        mark = {"ok": "✅", "warn": "⚠️", "bad": "🚨"}[row["level"]]
        print(f"{mark} #{row['id']} {row['label']}")
        for lv, t in row["flags"]:
            print(f"     {t}")
        if not row["flags"]:
            print("     nothing changed — still good")
    _LAST["pregame"] = out
    return out


# ========================================================== DATA CHECK =====

def run_checks():
    """Test every data source and report ok / warning / problem for each."""
    checks = []

    def chk(name, fn, optional=False):
        t0 = time.time()
        try:
            msg = fn()
            lvl = "ok"
        except Exception as err:  # noqa: BLE001
            msg, lvl = str(err)[:140], ("warn" if optional else "fail")
        checks.append((name, lvl, msg, time.time() - t0))
    today = _day()
    chk("ESPN scores & odds", lambda: f"{len(espn_scoreboard('NBA', today))} NBA games today")

    def inj():
        d = _get_json(f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_PATH['NBA']}/injuries", ttl_hours=1)
        return f"{sum(len(t.get('injuries') or []) for t in d.get('injuries', []))} NBA players listed"
    chk("ESPN injury report", inj)

    def box():
        t = espn_teams("NBA")[0]
        sc = team_schedule("NBA", t["id"], _season_start(today))
        done = sc[sc["completed"]]
        if done.empty:
            return f"{t['name']}: no finished games yet"
        bx = espn_box("NBA", done["id"].iloc[-1])
        L = historical_lines("NBA", done["id"].iloc[-1])
        return (f"{t['name']}: {len(done)} games, box score ok ({sum(len(v) for v in bx.values())} players)"
                + (f", closing line ok ({L['provider']})" if L else ", no closing line on that game"))
    chk("ESPN box scores + closing lines", box)

    def nfl():
        sch = _nfl_sched(_season_start(today))
        return f"{len(sch)} NFL games in this season's schedule"
    chk("NFL stats (nflverse)", nfl)

    def cfb():
        if not os.environ.get("CFBD_API_KEY"):
            raise RuntimeError("No key yet — add your free key in Settings (only needed for college football props)")
        return f"{len(_cfbd('/games', year=_season_start(today), team='Alabama', seasonType='regular'))} Alabama games found"
    chk("College football key", cfb, optional=True)
    chk("Underdog board", lambda: f"{len(underdog_board(None, today))} lines up today", optional=True)

    def odds():
        if not odds_key():
            raise RuntimeError("No key yet — free at the-odds-api.com (Settings → Sportsbook odds)")
        n = len(odds_events("NBA"))
        return f"{n} NBA games listed" + (f" · {_MKT['credits_left']} credits left" if _MKT["credits_left"] is not None else "")
    chk("Sportsbook odds (The Odds API)", odds, optional=True)

    def nba_off():
        df_ = nba_official_injuries()
        when_ = _OFFICIAL["nba"][2]
        if df_.empty:
            raise RuntimeError("couldn't read the NBA's official report (ESPN's injury page is still used)")
        return f"{len(df_)} players on the {when_} report"
    chk("Official NBA injury report", nba_off, optional=True)
    chk("NFL practice/injury report", lambda: f"{len(nfl_official_injuries())} players this week", optional=True)

    def trank():
        n = len(torvik_ratings())
        if not n:
            raise RuntimeError("couldn't read Bart Torvik's ratings (college hoops uses the app's own ratings)")
        return f"{n} college basketball teams rated"
    chk("College hoops ratings (Bart Torvik)", trank, optional=True)

    def spp():
        if not os.environ.get("CFBD_API_KEY"):
            raise RuntimeError("needs your college football key")
        n = len(sp_plus())
        if not n:
            raise RuntimeError("no SP+ ratings returned")
        return f"{n} college football teams rated"
    chk("College football ratings (SP+)", spp, optional=True)

    def refs():
        n = len(ref_table())
        if not n:
            raise RuntimeError("no saved NBA games with referee names yet — fills in as games download")
        return f"{n} NBA refs with a track record"
    chk("NBA referee tendencies", refs, optional=True)

    def pp():
        n = sum(len(prizepicks_board(sp_)) for sp_ in ("NBA", "NFL"))
        if not n:
            raise RuntimeError("Couldn't read PrizePicks' board from here (it often blocks servers) — optional")
        return f"{n} NBA/NFL lines up"
    chk("PrizePicks board", pp, optional=True)

    def wx():
        geo = _get_json("https://geocoding-api.open-meteo.com/v1/search", {"name": "Buffalo", "count": 1}, ttl_hours=24)
        return "forecasts reachable" if geo.get("results") else "reached, but no result"
    chk("Weather (Open-Meteo)", wx)

    def store():
        path = _store_path("check.tmp")
        with open(path, "w") as f:
            f.write("ok")
        os.remove(path)
        where = os.path.abspath(data_dir())
        return where + (" (Google Drive)" if "/content/drive/" in where else " (Hugging Face)" if _sync_cfg() else "")
    chk("Storage", store)

    def sync():
        if not _sync_cfg():
            raise RuntimeError("Off — only needed when hosted on Hugging Face")
        return f"{_dataset_name()} — {_SYNC['status']}" + (f", last saved {_SYNC['last']}" if _SYNC["last"] else "")
    chk("Online backup", sync, optional=True)

    def ten_res():
        y = today.year
        try:
            raw = _xlsx_rows(_ten_fetch(f"http://www.tennis-data.co.uk/{y}/{y}.xlsx", ttl_hours=12))
        except FileNotFoundError:
            y -= 1
            raw = _xlsx_rows(_ten_fetch(f"http://www.tennis-data.co.uk/{y}/{y}.xlsx", ttl_hours=12))
        m = _ten_norm_td(raw, "ATP")
        return f"{len(m):,} ATP matches in {y}, newest {m['date'].max().date()}"
    chk("Tennis results (tennis-data.co.uk)", ten_res, optional=True)
    chk("Tennis schedule (ESPN)", lambda: f"{len(ten_espn_day('ATP', today)) + len(ten_espn_day('WTA', today))} "
                                          "singles matches today (0 is normal in the off-season)", optional=True)
    chk("Tennis prices (Kalshi, free)", lambda: f"{len(ten_kalshi('ATP')) + len(ten_kalshi('WTA'))} open matches",
        optional=True)
    for name, lvl, msg, secs in checks:
        print(f"{ {'ok': '✅', 'warn': '⚠️', 'fail': '❌'}[lvl]} {name:32s} {msg}  ({secs:.1f}s)")
    return checks


# ================================================ EDGE TOOLS (learned + timing) =====
# Things most bettors skip. Each one is learned from YOUR graded data where possible,
# shrunk hard toward "no effect" until there's enough of it, and capped.

SIDE_PRIOR = -0.005       # starting lean: half a point toward the UNDER — learned from how far the
                          # real results land from the model's own over chance (props graded with
                          # this version of the math only), which replaces this over time
OLD_GEN_WEIGHT = 0.35     # props graded with an older version of the math count this much when
                          # learning confidence and the model-vs-sportsbook split
SIDE_SHRINK = 300         # graded props needed before the data outweighs the prior
SIDE_CAP = 0.04           # the under/over lean never moves a chance more than 4 points
BIAS_SHRINK = 40          # graded props of one stat before its self-correction is half-trusted
BIAS_CAP = 0.08           # a stat's self-correction never moves a projection more than 8%
NEW_LINE_MINUTES = 90     # a line first seen this recently is "new"
STACK_MIN = 0.15          # how linked two legs must be to count as a stack
_EDGE = {"t": 0, "side": {}, "bias": {}}


def _edge_stats():
    """Over/under lean and per-stat projection bias, from every graded prop the app checked.
    Worked out once a day (kept in settings) so every check that day uses the same numbers."""
    today = str(_day().date())
    if _EDGE.get("date") == today and _EDGE.get("gen") == MODEL_GEN and _EDGE.get("rules") == EDGE_RULES:
        return _EDGE
    st_ = get_settings().get("edge_stats") or {}
    if st_.get("date") == today and st_.get("gen") == MODEL_GEN and st_.get("rules") == EDGE_RULES:
        _EDGE.update(date=today, gen=MODEL_GEN, t=time.time(), side=st_.get("side", {}),
                     bias={tuple(k.split("|", 1)): v for k, v in (st_.get("bias") or {}).items()},
                     off={tuple(k.split("|", 2)): v for k, v in (st_.get("off") or {}).items()},
                     blend=st_.get("blend") or {}, caps=st_.get("caps") or {}, rules=EDGE_RULES)
        return _EDGE
    side, bias, off, blend = {}, {}, {}, {}
    caps = dict(st_.get("caps") or _EDGE.get("caps") or {})
    try:
        sh = load_graded_all()      # real checks + replays of past lines (see PROP REPLAY)
        g = sh[sh["result"].isin(["WIN", "LOSS", "PUSH"])].copy()
        g["a"] = pd.to_numeric(g["actual"], errors="coerce")
        g["L"] = pd.to_numeric(g["line"], errors="coerce")
        g["P"] = pd.to_numeric(g["projection"], errors="coerce")
        g = g.dropna(subset=["a", "L"]).drop_duplicates(["sport", "player", "stat", "line", "game_date"])
        g = g[g["a"] != g["L"]]
        # the lean and the per-stat bias are about THIS version's math, so they only learn from props
        # graded with it (older props were made by math this version already corrects)
        g["gen"] = pd.to_numeric(g["mv"], errors="coerce").fillna(0) if "mv" in g.columns else 0
        cur = g[g["gen"] >= MODEL_GEN].copy()
        rp = pd.to_numeric(cur["raw_prob"], errors="coerce")
        cur["p_raw_over"] = np.where(cur["pick"] == "OVER", rp, 1 - rp)
        cur = cur.dropna(subset=["p_raw_over"])
        cur["p_cal"] = [_calibrate(p_, stat=st_) for p_, st_ in zip(cur["p_raw_over"], cur["stat"])]
        for sp, grp in list(cur.groupby("sport")) + [("ALL", cur)]:
            n = len(grp)
            if n:
                y_ = (grp["a"] > grp["L"]).astype(float)
                rate = float(y_.mean())
                # how far reality landed from the model's OWN over chance — a model that already
                # prices the line right needs no lean, however often overs hit
                resid = float((y_ - grp["p_cal"]).sum())
                lean = (resid + SIDE_SHRINK * SIDE_PRIOR) / (n + SIDE_SHRINK)
                side[sp] = {"n": n, "over_rate": rate, "model_over": float(grp["p_cal"].mean()),
                            "lean": float(np.clip(lean, -SIDE_CAP, SIDE_CAP))}
        gp = cur.dropna(subset=["P"])
        for (sp, st), grp in gp.groupby(["sport", "stat"]):
            n = len(grp)
            if n >= 10:
                err = float((grp["a"] - grp["P"]).mean())
                bias[(sp, st)] = {"n": n, "err": err, "adj": err * n / (n + BIAS_SHRINK)}
        # kinds of pick that keep LOSING (e.g. college 3-pointer unders): judged on the props the
        # model actually leaned on (55%+), by sport · kind of stat · over/under
        strong = g[pd.to_numeric(g["prob"], errors="coerce") >= 0.55].copy()
        strong["won"] = ((strong["a"] > strong["L"]) == (strong["pick"] == "OVER")).astype(float)
        strong["grp"] = strong["stat"].map(stat_group)
        for (sp, grp_, side_), sub in strong.groupby(["sport", "grp", "pick"]):
            n = len(sub)
            hit = float(sub["won"].mean())
            if n >= CAT_OFF_MIN and hit + math.sqrt(0.25 / n) < CAT_OFF_LINE:
                off[(sp, grp_, side_)] = {"hit": hit, "n": n}
        # a whole kind of stat whose projections keep missing — judged on EVERY graded check of it,
        # any confidence, both sides (NBA rebounds: 48.5% of 136 by Dec 6). Comes back on by itself:
        # the automatic scans keep checking and grading it even while it's off.
        allc = g.copy()
        allc["won"] = ((allc["a"] > allc["L"]) == (allc["pick"] == "OVER")).astype(float)
        allc["grp"] = allc["stat"].map(stat_group)
        for (sp, grp_), sub in allc.groupby(["sport", "grp"]):
            n = len(sub)
            hit = float(sub["won"].mean())
            if n >= STAT_OFF_MIN and hit < STAT_OFF_LINE:
                off[(sp, grp_, "ALL")] = {"hit": hit, "n": n}
        blend = _learn_blend(g)
        caps = _learn_caps(g, caps)
    except Exception:  # noqa: BLE001
        pass
    _EDGE.update(t=time.time(), side=side, bias=bias, off=off, blend=blend, caps=caps, date=today, gen=MODEL_GEN,
                 rules=EDGE_RULES)
    try:
        save_settings(edge_stats={"date": today, "gen": MODEL_GEN, "rules": EDGE_RULES, "side": side, "bias": {f"{k[0]}|{k[1]}": v for k, v in bias.items()},
                                  "off": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in off.items()},
                                  "blend": blend, "caps": caps})
    except Exception:  # noqa: BLE001
        pass
    return _EDGE


def _learn_blend(g):
    """Model vs sportsbooks: which split of the vote would have predicted the graded props best."""
    out = {}
    if "model_p" not in g.columns or "mkt_p" not in g.columns:
        return out
    d = g.assign(mp=pd.to_numeric(g["model_p"], errors="coerce"), kp=pd.to_numeric(g["mkt_p"], errors="coerce"))
    d = d.dropna(subset=["mp", "kp"])
    d = d.assign(y=(d["a"] > d["L"]).astype(float))
    gen_ = pd.to_numeric(d["mv"], errors="coerce").fillna(0) if "mv" in d.columns else pd.Series(0, index=d.index)
    d = d.assign(wt=np.where(gen_ >= MODEL_GEN, 1.0, OLD_GEN_WEIGHT))   # older math counts less
    grid = np.linspace(0, 0.95, 20)
    for sp, sub in list(d.groupby("sport")) + [("ALL", d)]:
        n = len(sub)
        if n < 50 or (sp != "ALL" and n < 150):
            continue
        mp, kp, y, wt = sub["mp"].to_numpy(), sub["kp"].to_numpy(), sub["y"].to_numpy(), sub["wt"].to_numpy()

        def loss(w):
            p = np.clip((1 - w) * mp + w * kp, 0.02, 0.98)
            return float(-np.sum(wt * (y * np.log(p) + (1 - y) * np.log(1 - p))) / np.sum(wt))
        best = float(min(grid, key=loss))
        w = (n * best + BLEND_SHRINK * BOOK_WEIGHT) / (n + BLEND_SHRINK)
        out[sp] = {"n": n, "best": best, "w": float(np.clip(w, 0.2, BLEND_CAP)),
                   "model_loss": loss(0.0), "market_loss": loss(0.95)}
    return out


CAT_OFF_MIN = 40      # graded leans of one kind before it can be switched off
CAT_OFF_LINE = 0.52   # switched off when even its hit rate + one margin of error is under this
STAT_OFF_MIN = 100    # graded checks of one kind of stat (any confidence) before the whole stat can be switched off
STAT_OFF_LINE = 0.50  # ...switched off when the model's own leans on it can't beat a coin flip (every other
                      # NBA stat was 54-63% on Dec 6; rebounds 48.5% of 136)
EDGE_RULES = 2        # bump when the daily learning adds a rule, so today's saved numbers are worked out again


def learned_cap(sport):
    """(low, high) for all the game factors combined — the starting cap, moved by graded results."""
    lo, hi = TOTAL_ADJ_CAP[sport]
    c = ((_edge_stats().get("caps") or {}).get(sport)) or {}
    return float(c.get("lo", lo)), float(c.get("hi", hi))


def _learn_caps(g, prev):
    """Widen a side of the cap when capped props kept landing past it, narrow it when they didn't."""
    out = {}
    if "adj_raw" not in g.columns:
        return dict(prev or {})
    d = g.assign(raw=pd.to_numeric(g["adj_raw"], errors="coerce"), used=pd.to_numeric(g["adj_used"], errors="coerce"))
    d = d.dropna(subset=["raw", "used", "P"])
    d = d[(d["raw"] - d["used"]).abs() > 1e-6]
    for sp in TOTAL_ADJ_CAP:
        lo, hi = (prev or {}).get(sp, {}).get("lo", TOTAL_ADJ_CAP[sp][0]), (prev or {}).get(sp, {}).get("hi", TOTAL_ADJ_CAP[sp][1])
        sub = d[d["sport"] == sp]
        info = {"lo": lo, "hi": hi}
        for side, mask in (("hi", sub["raw"] > sub["used"]), ("lo", sub["raw"] < sub["used"])):
            s_ = sub[mask]
            info[f"n_{side}"] = len(s_)
            if len(s_) < CAP_LEARN_MIN:
                continue
            # where the full (uncapped) projection would have been
            full = s_["P"] * s_["raw"] / s_["used"]
            # share of results that went past the capped projection, toward the full one
            past = ((s_["a"] > s_["P"]) if side == "hi" else (s_["a"] < s_["P"])).mean()
            over = ((s_["a"] > full) if side == "hi" else (s_["a"] < full)).mean()
            info[f"past_{side}"] = float(past)
            if past >= 0.58 and over >= 0.40:      # the cap kept cutting off real effects
                step = CAP_STEP
            elif past <= 0.45:                     # even the capped number went too far
                step = -CAP_STEP
            else:
                continue
            if side == "hi":
                info["hi"] = float(np.clip(hi + step, TOTAL_ADJ_CAP[sp][1] - 0.05, CAP_HARD[1]))
            else:
                info["lo"] = float(np.clip(lo - step, CAP_HARD[0], TOTAL_ADJ_CAP[sp][0] + 0.05))
        out[sp] = info
    return out


def blend_weight(sport):
    """The markets' share of a prop's final chance (2+ books). Starts at BOOK_WEIGHT; once graded
    props have both the model's and the books' chance saved, it's learned from which one was
    right more often — shrunk hard toward the start until there are plenty."""
    b = (_edge_stats().get("blend") or {})
    v = b.get(sport) or b.get("ALL")
    return float(v["w"]) if v else BOOK_WEIGHT


def category_off(sport, stat, pick):
    """Why this kind of pick is switched off (it's been losing), or None. Re-judged every
    morning, so it comes back on by itself once it stops losing."""
    offs = _edge_stats().get("off") or {}
    v = offs.get((sport, stat_group(stat), "ALL"))
    if v:
        return (f"{sport} {stat_group(stat)} props have hit only {v['hit']:.0%} of {v['n']} graded checks "
                f"(overs and unders) — the projections for this stat keep missing")
    v = offs.get((sport, stat_group(stat), pick))
    if not v:
        return None
    return (f"{sport} {stat_group(stat)} {'overs' if pick == 'OVER' else 'unders'} have hit only "
            f"{v['hit']:.0%} of {v['n']} graded leans")


def side_lean(sport):
    """(lean, note): + leans OVER, − leans UNDER, in probability points."""
    e = _edge_stats()["side"]
    s = e.get(sport) or e.get("ALL")
    if not s:
        return SIDE_PRIOR, "no props graded with the new math yet — using a tiny starting lean toward unders"
    if "model_over" in s:
        return s["lean"], (f"overs hit {s['over_rate']:.0%} of {s['n']} graded lines vs the model's "
                           f"{s['model_over']:.0%}")
    return s["lean"], f"overs hit {s['over_rate']:.0%} of {s['n']} graded lines"


def stat_bias(sport, stat, line):
    """Projection correction for a stat the model keeps missing in one direction."""
    b = _edge_stats()["bias"].get((sport, stat))
    if not b:
        return 0.0, ""
    cap = BIAS_CAP * max(abs(line), 1.0)
    adj = float(np.clip(b["adj"], -cap, cap))
    if abs(adj) < 0.05:
        return 0.0, ""
    return adj, (f"self-correction: the model has {'under' if b['err'] > 0 else 'over'}-projected {stat} by "
                 f"{abs(b['err']):.1f} on {b['n']} graded props")


def line_timing(sport, player, stat, line, date):
    """When Underdog first showed this prop today and whether they've moved it."""
    try:
        h = board_history(date)
    except Exception:  # noqa: BLE001
        return None
    if h.empty:
        return None
    h = h[(h["sport"] == sport) & (h["stat"] == stat) & _name_match(h["player"], player)]
    if h.empty:
        return None
    first, last = h.iloc[0], h.iloc[-1]
    ts0 = pd.Timestamp(first["ts"])
    now = pd.Timestamp.now(tz="America/New_York").tz_localize(None)
    return {"first_seen": str(first["ts"])[11:16], "first_line": float(first["line"]),
            "line_now": float(last["line"]), "moves": int(h["line"].astype(float).diff().fillna(0).ne(0).sum()),
            "minutes_old": max(0, int((now - ts0).total_seconds() // 60)),
            "new": (now - ts0).total_seconds() < NEW_LINE_MINUTES * 60 and len(h) == 1}


def news_since_line(sport, team_name, first_seen_ts, date):
    """Teammates listed OUT on today's injury report while the line hasn't moved."""
    if _replaying():
        return []
    try:
        inj = espn_injuries(sport)
    except Exception:  # noqa: BLE001
        return []
    if inj.empty or not team_name:
        return []
    today = str(pd.Timestamp(date).date())
    t = inj[(inj["team"].map(_norm_name) == _norm_name(team_name))
            & inj["status"].astype(str).str.lower().isin(["out", "doubtful"]) & (inj["date"] == today)]
    return list(t["player"])[:4]


def steady_score(r):
    """How steady his minutes/touches are (1 = rock solid). Steadier = safer leg."""
    us = [g_["usage"] for g_ in r.get("recent_games", []) if g_.get("usage")]
    if len(us) < 5:
        return None
    m = float(np.mean(us))
    return float(np.clip(1 - np.std(us) / m, 0, 1)) if m > 0 else None


def find_middles(results, min_gap=None):
    """Props where Underdog and PrizePicks disagree enough that OVER the lower line and
    UNDER the higher one can BOTH win."""
    out = []
    for r in results:
        mk = r.get("market") or {}
        pp = mk.get("pp_line")
        if pp is None or r.get("middle_p") is None:
            continue
        lo, hi = sorted([r["line"], pp])
        gap = hi - lo
        need = min_gap if min_gap is not None else max(1.0, 0.05 * abs(r["line"]))
        if gap < need:
            continue
        p_mid = r["middle_p"]
        if p_mid < 0.08:
            continue
        over_site = "Underdog" if r["line"] <= pp else "PrizePicks"
        under_site = "PrizePicks" if over_site == "Underdog" else "Underdog"
        out.append({"r": r, "lo": lo, "hi": hi, "p_mid": p_mid, "over_site": over_site, "under_site": under_site})
    return sorted(out, key=lambda x: -x["p_mid"])


def find_stacks(results, min_prob=0.53, top=8):
    """Pairs of legs that tend to win together (same game) — each makes the other likelier."""
    legs = [r for r in results if r.get("prob", 0) >= min_prob and r.get("game_id")]
    out = []
    for a, b in itertools.combinations(legs, 2):
        if a["player"] == b["player"]:
            continue
        rho, how = leg_correlation(a, b)
        if not rho:
            continue
        sgn = _leg_sign(a) * _leg_sign(b)
        eff = rho * sgn
        if eff < STACK_MIN:
            continue
        hits, _ = joint_hits([a, b], n=20000)
        both = float(hits.all(axis=1).mean())
        out.append({"a": a, "b": b, "rho": eff, "how": how, "both": both,
                    "lift": both - a["prob"] * b["prob"]})
    return sorted(out, key=lambda x: -x["both"])[:top]


def exposure_warnings(day=None):
    """Too much riding on one player or one game across today's saved entries/picks."""
    day = str(_day(day).date())
    df = load_picks()
    mine = df[(df["source"] == "me") & (df["game_date"] == day)]
    out = []
    if mine.empty:
        return out
    ents = load_entries()
    ents = ents[(ents["game_date"] == day) & (ents["status"] == "pending")] if len(ents) else ents
    if len(ents):     # a $1 lottery ticket reuses picks on purpose — don't count it as exposure
        lot = (pd.to_numeric(ents["n"], errors="coerce") >= 5) & \
              (pd.to_numeric(ents["stake"], errors="coerce").fillna(0) <= LOTTERY_STAKE)
        ents = ents[~lot]
    if len(ents) >= 2:
        by_id = mine.set_index(mine["id"].astype(str))
        count, game_legs, game_ents = {}, {}, {}
        for eid, legs in zip(ents["entry_id"], ents["legs"]):
            rows = [by_id.loc[i] for i in str(legs).split(";") if i in by_id.index]
            for pl in {r_["player"] for r_ in rows if r_["kind"] == "prop"}:
                count[pl] = count.get(pl, 0) + 1
            for r_ in rows:
                g_ = str(r_["game_id"] or "")
                if g_:
                    game_legs[g_] = game_legs.get(g_, 0) + 1
                    game_ents.setdefault(g_, set()).add(str(eid))
        for pl, c in count.items():
            if c >= 2 and c / len(ents) >= 0.4:
                out.append(f"{pl} is in {c} of your {len(ents)} entries today — one bad night from him "
                           f"sinks {'both' if c == 2 else 'all ' + str(c)}.")
        for g_, c in game_legs.items():
            if len(game_ents[g_]) >= 3 or (c >= 3 and len(game_ents[g_]) >= 2 and c > len(game_ents[g_]) + 1):
                sub = mine[mine["game_id"].astype(str) == g_]
                teams = " / ".join(sorted({str(x) for x in pd.concat([sub["team"], sub["opponent"]]) if str(x)}))[:40]
                names = ", ".join(sub["player"].unique()[:3])
                out.append(f"{c} legs across {len(game_ents[g_])} entries come from one game"
                           f"{' (' + teams + ')' if teams else ''}: {names}… — one blowout or cold night "
                           "and those entries all lose. Try to keep it to about 2.")
        return out
    props = mine[mine["kind"] == "prop"]
    by_game = props.groupby("game_id").size()
    for gid, c in by_game.items():
        if gid and c >= 4 and c / len(props) >= 0.5:
            names = ", ".join(props[props["game_id"] == gid]["player"].unique()[:3])
            out.append(f"{c} of your {len(props)} picks today are from one game ({names}…) — "
                       "one blowout or slow pace hits them all.")
    return out


def tilt_warning():
    """Signs of chasing losses: bigger stakes after a losing day, or lots of entries after losses."""
    ents = load_entries()
    if len(ents) < 3:
        return ""
    ents = ents.copy()
    ents["stake_f"] = pd.to_numeric(ents["stake"], errors="coerce").fillna(0)
    ents["profit_f"] = pd.to_numeric(ents["profit"], errors="coerce")
    today = str(_day().date())
    past = ents[ents["logged"] < today]
    now = ents[ents["logged"] == today]
    if past.empty or now.empty:
        return ""
    last_day = past["logged"].max()
    last = past[past["logged"] == last_day]
    lost_last = last["profit_f"].sum() < 0 if last["profit_f"].notna().any() else False
    usual = past["stake_f"][past["stake_f"] > 0].median() if (past["stake_f"] > 0).any() else 0
    big = usual and now["stake_f"].max() >= 2 * usual
    many = len(now) >= max(4, 2 * past.groupby("logged").size().median())
    if lost_last and (big or many):
        return ("⚠️ Yesterday was a losing day and today's entries are "
                + ("bigger than usual" if big else "more than usual")
                + ". That's the classic chase. Same-size stakes win back losses — bigger ones dig deeper.")
    return ""


# (shadow log keeps the UNcorrected projection so the self-correction measures the raw model
#  and doesn't chase its own tail)

# ----- automatic backtest: once a day (in the background when the app opens) it grades
# yesterday's checked props, replays this season's game picks against the real closing
# lines, and uses the results to tune how confident each sport's game picks are. A market
# (e.g. NBA totals) that has LOST in the replay over enough picks stops being recommended.

AUTO_BT = {"state": "not run", "msg": ""}
AUTO_BT_MIN_PICKS = 60          # replay picks needed before a market can be switched off
AUTO_BT_SHRINK = 200            # how hard the learned confidence is pulled toward the default


def auto_backtest(sports=("NBA", "NFL"), force=False):
    today = str(_day().date())
    st = get_settings()
    saved = dict(st.get("auto_bt") or {})
    AUTO_BT.update(state="running", msg="grading yesterday's props…")
    msgs = []
    try:
        n = grade_shadow()
        if n:
            msgs.append(f"graded {n} props")
        AUTO_BT["msg"] = "replaying past props with today's math…"
        try:
            rp_msg = replay_props()
            msgs.append(rp_msg)
            _EDGE["date"] = None           # learn from the new replays right away
            save_settings(edge_stats={})
        except Exception as err:  # noqa: BLE001
            msgs.append(f"replay skipped ({str(err)[:60]})")
        lc = learn_calibration(force=True)
        if lc:
            msgs.append(lc.replace("\n", " · "))
    except Exception as err:  # noqa: BLE001
        msgs.append(f"prop grading skipped ({str(err)[:60]})")
    for sport in sports:
        if not force and (saved.get(sport) or {}).get("date") == today:
            continue
        AUTO_BT["msg"] = f"replaying the {sport} season…"
        try:
            sm = backtest_real(sport, include_last=False)
        except Exception as err:  # noqa: BLE001
            msgs.append(f"{sport}: {str(err)[:80]}")
            continue
        msgs.append(learn_from_backtest(sport, sm, saved))
    save_settings(auto_bt=saved)
    _apply_auto_bt(saved)
    AUTO_BT.update(state="done", msg=" · ".join(msgs) or "already up to date today")
    return AUTO_BT["msg"]


def learn_from_backtest(sport, sm, saved=None):
    """Turn a season replay into changes: how confident this sport's game picks should be,
    and which kinds of game pick to stop recommending. Used by the daily run AND the 🧪 tab."""
    persist = saved is None
    if persist:
        saved = dict(get_settings().get("auto_bt") or {})
    df = sm["df"]
    k0 = CALIBRATION_TEAM                                      # the default it's pulled back toward
    adj, notes = {}, []
    b0 = 1 - TEAM_MARKET_WEIGHT
    if "mm" in df.columns:
        # LEARN from every game it replayed (not just picks): how far the final score landed from
        # the line, vs. how far the model disagreed with the line. Slope b = how much of the
        # model's disagreement turned out real (0 = none, 1 = all); a = a steady lean the market
        # misses (e.g. home teams, or overs). Pulled toward the default until there's plenty of data.
        for key, xcol, ycol, line_col, sd in (("spread", "mm", "act", "sl", MARGIN_SD[sport]),
                                              ("total", "mt", "rt", "tl", TOTAL_SD[sport])):
            d_ = df[df["market"] == ("SPREAD" if key == "spread" else "TOTAL")].dropna(
                subset=[xcol, ycol, line_col]).drop_duplicates(["date", "game"])
            if len(d_) < 40:
                continue
            mkt_v = -d_[line_col].astype(float) if key == "spread" else d_[line_col].astype(float)
            x = d_[xcol].astype(float).values - mkt_v.values
            y = d_[ycol].astype(float).values - mkt_v.values
            n = len(x)
            X = np.column_stack([np.ones(n), x])
            lam = np.diag([ADJ_PRIOR_GAMES, ADJ_PRIOR_GAMES * max(float(np.mean(x ** 2)), 1e-6)])
            theta = np.linalg.solve(X.T @ X + lam, X.T @ y + lam @ np.array([0.0, b0]))
            a_, b_ = float(np.clip(theta[0], -0.1 * sd, 0.1 * sd)), float(np.clip(theta[1], 0.0, 1.0))
            adj[key] = (round(a_, 2), round(b_, 3))
            word = "spreads" if key == "spread" else "totals"
            lean = ("" if abs(a_) < 0.2 else
                    f", lean {abs(a_):.1f} pts toward the {('home team' if a_ > 0 else 'road team') if key == 'spread' else ('OVER' if a_ > 0 else 'UNDER')}")
            notes.append(f"{word}: the model's disagreement with the line now counts {b_:.0%} (was {b0:.0%}){lean}")
    # confidence, re-fit on the CORRECTED chances
    g = df[df["market"].isin(["SPREAD", "TOTAL"]) & df["result"].isin(["WIN", "LOSS"])].copy()
    k_cur = TEAM_CAL_BY_SPORT.get(sport, CALIBRATION_TEAM)
    k_new = k_cur
    if len(g) >= 40:
        y = (g["result"] == "WIN").astype(float).to_numpy(copy=True)
        if adj and "mm" in g.columns:
            raw = np.full(len(g), 0.5)
            for i, row in enumerate(g.itertuples(index=False)):
                if row.market == "SPREAD" and "spread" in adj:
                    a_, b_ = adj["spread"]
                    ph_ = p_cover(sport, -row.sl + b_ * (row.mm + row.sl) + a_, row.sl)
                    # the replay's side: home if its cover chance was >= .5; recompute that side
                    home_side = ph_ >= 0.5
                    won_home = (row.act + row.sl) > 0
                    raw[i] = ph_ if home_side else 1 - ph_
                    y[i] = float(won_home == home_side)
                elif row.market == "TOTAL" and "total" in adj:
                    a_, b_ = adj["total"]
                    po_ = float(norm.cdf((b_ * (row.mt - row.tl) + a_) / TOTAL_SD[sport]))
                    over = (b_ * (row.mt - row.tl) + a_) >= 0
                    raw[i] = po_ if over else 1 - po_
                    y[i] = float((row.rt > row.tl) == over)
                else:
                    raw[i] = 0.5 + (row.prob - 0.5) / max(k_cur, 0.05)
            raw = np.clip(raw, 0.01, 0.99)
        else:
            raw = np.clip(0.5 + (g["prob"].astype(float).values - 0.5) / max(k_cur, 0.05), 0.01, 0.99)
        best_k, best_ll = k0, np.inf
        for k in np.linspace(0.05, 1.0, 39):   # never MORE confident than the raw model
            p_ = np.clip(0.5 + (raw - 0.5) * k, 0.01, 0.99)
            ll = -np.mean(y * np.log(p_) + (1 - y) * np.log(1 - p_))
            if ll < best_ll:
                best_k, best_ll = float(k), ll
        k_new = round((len(g) * best_k + AUTO_BT_SHRINK * k0) / (len(g) + AUTO_BT_SHRINK), 3)
    markets = {mk: {kk: (None if isinstance(vv, float) and np.isnan(vv) else vv)
                    for kk, vv in v.items() if kk in ("picks", "wins", "losses", "units", "roi", "win_pct")}
               for mk, v in sm["markets"].items()}
    if adj and "mm" in df.columns:
        try:   # judge each kind of pick by how it does WITH the new corrections
            markets = _rescore(df, sport, adj, k_new)
            notes.append("re-graded the replay with the new math: " + ", ".join(
                f"{mk.lower()} {v['wins']}-{v['losses']}" + (f" ({v['roi']:+.1%})" if v["roi"] is not None else "")
                for mk, v in markets.items() if v["picks"]))
        except Exception as err:  # noqa: BLE001
            notes.append(f"(couldn't re-grade: {str(err)[:60]})")
    saved[sport] = {"date": str(_day().date()), "k": k_new, "n": int(len(g)), "from": sm["from"], "to": sm["to"],
                    "adj": {k_: list(v_) for k_, v_ in adj.items()}, "markets": markets}
    off = [mk for mk in ("SPREAD", "TOTAL", "ML") if market_off(sport, mk, saved)]
    if persist:
        save_settings(auto_bt=saved)
        _apply_auto_bt(saved)
    return (f"{sport}: replayed {sm['from']}–{sm['to']} · " + ("; ".join(notes) + " · " if notes else "")
            + f"game-pick confidence {k_cur:.2f} → {k_new:.2f}"
            + (f" · switched off: {', '.join(m_.lower() for m_ in off)}" if off else ""))


def _rescore(df, sport, adj, k, level="Normal"):
    """Re-grade the replay with the NEW corrections — so a kind of pick that was switched off
    gets switched back on as soon as the corrected math would have made money."""
    lvl = STRICTNESS[level]
    cal = (lambda p_: 0.5 + (p_ - 0.5) * k)
    out = {mk: {"picks": 0, "wins": 0, "losses": 0, "units": 0.0} for mk in ("SPREAD", "TOTAL", "ML")}
    seen = set()
    for row in df.itertuples(index=False):
        key = (row.date, row.game)
        if key in seen:
            continue
        seen.add(key)
        a_s, b_s = adj.get("spread", (0.0, 1 - TEAM_MARKET_WEIGHT))
        a_t, b_t = adj.get("total", (0.0, 1 - TEAM_MARKET_WEIGHT))
        picks = []
        if not np.isnan(row.sl):
            marg = -row.sl + b_s * (row.mm + row.sl) + a_s
            pc = cal(p_cover(sport, marg, row.sl))
            home = pc >= 0.5
            p_ = pc if home else 1 - pc
            if abs(-row.mm - row.sl) >= EDGE_TO_FLAG[sport] * lvl["edge"] and p_ >= lvl["team"]:
                v = row.act + row.sl
                if v != 0:
                    picks.append(("SPREAD", (v > 0) == home, row.soh if home else row.soa))
        if not np.isnan(row.tl):
            po = cal(float(norm.cdf((row.tl + b_t * (row.mt - row.tl) + a_t - row.tl) / TOTAL_SD[sport])))
            over = po >= 0.5
            p_ = po if over else 1 - po
            if abs(row.mt - row.tl) >= EDGE_TO_FLAG[sport] * lvl["edge"] and p_ >= lvl["team"] and row.rt != row.tl:
                picks.append(("TOTAL", (row.rt > row.tl) == over, row.oo if over else row.uo))
        if not (np.isnan(row.mkt) or np.isnan(row.sl) or row.act == 0):
            marg = -row.sl + b_s * (row.mm + row.sl) + a_s
            ph = cal(0.5 * p_win(sport, marg) + 0.5 * row.mkt)
            edge = ph - row.mkt
            home = edge > 0
            p_ = ph if home else 1 - ph
            if abs(edge) >= lvl["ml"] and p_ >= 0.40:
                picks.append(("ML", (row.act > 0) == home, row.mlh if home else row.mla))
        for mk, won, odds in picks:
            o = out[mk]
            o["picks"] += 1
            o["wins" if won else "losses"] += 1
            o["units"] += _payout(odds if not (odds is None or (isinstance(odds, float) and np.isnan(odds))) else -110) \
                if won else -1.0
    for o in out.values():
        o["roi"] = o["units"] / o["picks"] if o["picks"] else None
        o["win_pct"] = o["wins"] / o["picks"] if o["picks"] else None
    return out


def market_off(sport, market, saved=None):
    """A kind of game pick is switched off when the replay shows it losing over enough picks:
    spreads/totals by win % (under 50%), moneylines by return (they win less than half by design)."""
    saved = saved if saved is not None else (get_settings().get("auto_bt") or {})
    v = (saved.get(sport) or {}).get("markets", {}).get(market)
    if not v:
        return None
    wl = (v.get("wins") or 0) + (v.get("losses") or 0)
    if wl < AUTO_BT_MIN_PICKS:
        return None
    if market == "ML":
        roi = v.get("roi")
        return f"moneylines returned {roi:+.1%} over {wl} picks" if roi is not None and roi < 0 else None
    w = v["wins"] / wl
    return f"{market.lower()} picks went {w:.0%} over {wl}" if w < 0.5 else None


BREAK_EVEN_110 = 110 / 210   # a −110 spread/total needs 52.4% to break even
LIVE_OFF_DAYS = 30     # the real record that judges a kind of game pick: games from the last 30 days
LIVE_OFF_MIN = 60      # graded real picks of one kind (sport · market) before it can be switched off
_LIVE_REC = {"t": 0.0, "rec": {}}


def live_market_record():
    """{(sport, market): {"n", "wins", "hit", "roi"}} from every graded game pick in picks.csv —
    yours and the model's daily ones — from the last LIVE_OFF_DAYS days. Moneylines also get their
    return at the saved price, since a winning underdog pays more than it risks."""
    if time.time() - _LIVE_REC["t"] < 120:
        return _LIVE_REC["rec"]
    rec = {}
    try:
        df = load_picks()
        g = df[(df["kind"] == "team") & df["result"].isin(["WIN", "LOSS"])].copy()
        gd = pd.to_datetime(g["game_date"], errors="coerce")
        g = g[gd >= _day() - pd.Timedelta(days=LIVE_OFF_DAYS)]
        # the same bet saved by you and by the model counts once
        g = g.drop_duplicates(["sport", "game_id", "stat", "pick"])
        for (sp, mk), sub in g.groupby(["sport", "stat"]):
            w = (sub["result"] == "WIN").to_numpy()
            r_ = {"n": len(sub), "wins": int(w.sum()), "hit": float(w.mean()), "roi": None}
            if mk == "ML":
                o = pd.to_numeric(sub["line"], errors="coerce").to_numpy()
                ok = ~np.isnan(o) & (o != 0)
                if ok.any():
                    pay = np.where(o[ok] > 0, o[ok] / 100, 100 / np.abs(o[ok]))
                    r_["roi"] = float(np.where(w[ok], pay, -1.0).mean())
            rec[(sp, mk)] = r_
    except Exception:  # noqa: BLE001
        rec = {}
    _LIVE_REC.update(t=time.time(), rec=rec)
    return rec


def live_market_off(sport, market):
    """Why this kind of game pick is kept out of Best bets based on REAL results, or None.
    Moneylines stay out unless turned on in Settings (on Dec 6 the model's moneylines had won 33% of
    126 at −19% return — it kept rating teams well above what the books did). Spreads and totals
    are switched off when the last 30 days of graded picks fall under the 52.4% a −110 bet needs;
    as older games age out of the window they come back on and get re-tested."""
    v = live_market_record().get((sport, market))
    if market == "ML":
        if get_settings().get("daily_ml"):
            if v and v["n"] >= LIVE_OFF_MIN and v["roi"] is not None and v["roi"] < 0:
                return f"{sport} moneylines returned {v['roi']:+.0%} over your last {v['n']} graded — switched off for now"
            return None
        return ("moneylines are off in Best bets" + (f" ({sport} record: {v['wins']}-{v['n'] - v['wins']}"
                                                      + (f", {v['roi']:+.0%} return" if v["roi"] is not None else "") + ")"
                                                      if v else "") + " — turn them on in Settings")
    if v and v["n"] >= LIVE_OFF_MIN and v["hit"] < BREAK_EVEN_110:
        return (f"{sport} {market.lower()} picks went {v['wins']}-{v['n'] - v['wins']} ({v['hit']:.0%}) over the "
                f"last {LIVE_OFF_DAYS} days — under the {BREAK_EVEN_110:.1%} needed, switched off for now")
    return None



def _apply_auto_bt(saved=None):
    saved = saved if saved is not None else (get_settings().get("auto_bt") or {})
    for sport, v in saved.items():
        if v.get("k"):
            TEAM_CAL_BY_SPORT[sport] = float(v["k"])
        if v.get("adj"):
            GAME_ADJ[sport] = {k_: tuple(v_) for k_, v_ in v["adj"].items()}


def market_record(sport, market):
    """What the replay says about one kind of game pick: (win %, picks) or None."""
    v = ((get_settings().get("auto_bt") or {}).get(sport) or {}).get("markets", {}).get(market)
    if not v or not v.get("picks"):
        return None
    wl = (v.get("wins") or 0) + (v.get("losses") or 0)
    return ((v["wins"] / wl) if wl else None, wl, v.get("roi"))


def start_auto_backtest():
    if not get_settings().get("auto_backtest", True) or AUTO_BT["state"] == "running":
        return
    sports = [s_ for s_ in (get_settings().get("warm_sports") or ["NBA", "NFL"]) if s_ in ("NBA", "NFL", "CBB", "CFB")]
    threading.Thread(target=auto_backtest, args=(tuple(sports),), daemon=True).start()


# ----- warm-up: when the app opens, quietly download the games of every team playing
# today (in the background, gently), so the first Best bets run doesn't start cold.

WARM = {"state": "not started", "teams_done": 0, "teams": 0, "sports": []}


def warm_up(sports=("NBA", "NFL"), date=None):
    when = _day(date)
    WARM.update(state="running", teams_done=0, teams=0, sports=list(sports))
    start = _season_start(when)
    jobs = []
    for sport in sports:
        try:
            games = [g for g in (_parse_event(e) for e in espn_scoreboard(sport, when)) if g and not g["completed"]]
        except Exception:  # noqa: BLE001
            continue
        if not games:
            continue
        try:
            prizepicks_board(sport)
        except Exception:  # noqa: BLE001
            pass
        if sport in ("NBA", "CBB"):
            seasons = (start - 1, start) if sport == "NBA" else (start,)
            for g in games:
                for t in (g["home"], g["away"]):
                    jobs.append((sport, t["id"], seasons))
        else:
            jobs.append((sport, None, ()))
    WARM["teams"] = len(jobs)
    for sport, tid, seasons in jobs:
        try:
            if tid is None:
                season_results(sport, when, verbose=False)
            for ss in seasons:
                sc = team_schedule(sport, tid, ss)
                done = sc[sc["completed"] & (sc["date"] < when)]
                _parallel(lambda gid: espn_box(sport, gid), list(done["id"]), workers=3)
        except Exception:  # noqa: BLE001
            pass
        WARM["teams_done"] += 1
    WARM["state"] = "done"
    try:
        save_cache()
    except Exception:  # noqa: BLE001
        pass
    if odds_key():
        try:
            odds_events(sports[0] if sports[0] in ODDS_SPORT else "NBA")   # free — tells us credits left
        except Exception:  # noqa: BLE001
            pass
    start_auto_backtest()


# ================================================================ HEALTH CHECK =====
# Once a day (and whenever you press the button) the app tests itself: every data source,
# a real prop and a real game, saving, the backup, the background jobs and the learned
# numbers. Anything wrong goes in a report you can copy and send to Claude for a fix.
HEALTH = {"state": "", "summary": "", "problems": 0, "report": "", "when": ""}


def self_test(sport="NBA"):
    import platform
    import traceback
    lines, problems, warnings_ = [], [], []

    def step(name, fn, optional=False):
        t0 = time.time()
        try:
            msg = fn()
            lines.append(f"✅ {name}: {msg} ({time.time() - t0:.1f}s)")
        except Exception as err:  # noqa: BLE001
            tb = "".join(traceback.format_exception(type(err), err, err.__traceback__))[-1200:]
            tag = "⚠️" if optional else "❌"
            lines.append(f"{tag} {name}: {type(err).__name__}: {str(err)[:200]}")
            (warnings_ if optional else problems).append((name, tb))

    HEALTH["state"] = "running"
    today = _day()
    # 1. every data source (the same list as Settings → Data check)
    try:
        for name, lvl, msg, secs in run_checks():
            if lvl == "ok":
                lines.append(f"✅ {name}: {msg}")
            else:
                lines.append(f"{'⚠️' if lvl == 'warn' else '❌'} {name}: {msg}")
                (warnings_ if lvl == "warn" else problems).append((name, msg))
    except Exception as err:  # noqa: BLE001
        problems.append(("data check", str(err)))

    # 2. saving works
    def save_ok():
        pth = os.path.join(data_dir(), ".health_test")
        with open(pth, "w") as f:
            f.write("ok")
        with open(pth) as f:
            assert f.read() == "ok"
        os.remove(pth)
        load_picks()
        load_entries()
        return f"writes and reads fine in {data_dir()}"
    step("Saving picks/settings", save_ok)

    # 3. online backup
    if os.environ.get("SPACE_ID"):
        step("Online backup token", check_hf_token)

    # 4. a real prop, start to finish
    def one_prop():
        cand = None
        try:
            board = underdog_board([sport], today)
            cand = next((c for c in board if c.get("stat") in STATS.get(sport, [])), None)
        except Exception:  # noqa: BLE001
            cand = None
        if not cand:
            return "no Underdog props up right now — skipped"
        r = analyze(sport, cand["player"], cand["stat"], float(cand["line"]), game_date=today, quiet=True)
        assert 0 < r["prob"] < 1, f"chance out of range: {r['prob']}"
        assert np.isfinite(r["projection"]), "projection isn't a number"
        return f"{r['player']} {r['pick']} {r['line']:g} {r['stat']} → {r['prob']:.0%}, projection {r['projection']:.1f}"
    step(f"Analyze a real {sport} prop", one_prop)

    # 5. a real game, start to finish
    def one_game():
        games = [g for g in (_parse_event(e) for e in espn_scoreboard(sport, today)) if g and not g["completed"]]
        if not games:
            return f"no {sport} games left today — skipped"
        g = games[0]
        ga = predict_game(sport, g["home"]["name"], None, str(today.date()), False)
        assert ga and ga.get("bets") is not None
        return f"{g['away']['abbr']} @ {g['home']['abbr']}: {len(ga['bets'])} bet types checked"
    step(f"Analyze a real {sport} game", one_game)

    # 6. background jobs
    def jobs():
        bits = [f"warm-up {WARM['state']}", f"grader {'running' if _GRADER['thread'] and _GRADER['thread'].is_alive() else 'not started'}",
                f"auto-scan {'on' if AUTO_SCAN['thread'] and AUTO_SCAN['thread'].is_alive() else 'not started'}"
                + (f" (last {AUTO_SCAN['last']})" if AUTO_SCAN["last"] else ""),
                f"daily backtest {AUTO_BT['state']}"]
        return " · ".join(bits)
    step("Background jobs", jobs, optional=True)

    # 7. learned numbers are sane
    def learned():
        bad = []
        if not 0.05 <= CALIBRATION <= 1.3:
            bad.append(f"prop confidence {CALIBRATION}")
        bad += [f"{k} {v}" for k, v in CAL_BY_STAT.items() if not 0.05 <= v <= 1.3]
        bad += [f"{k} game confidence {v}" for k, v in TEAM_CAL_BY_SPORT.items() if not 0.05 <= v <= 1.3]
        if bad:
            raise ValueError("odd learned values: " + ", ".join(bad))
        return (f"prop confidence {CALIBRATION:.2f}"
                + (" · by stat: " + ", ".join(f"{k} {v:.2f}" for k, v in CAL_BY_STAT.items()) if CAL_BY_STAT else "")
                + (" · games: " + ", ".join(f"{k} {v:.2f}" for k, v in TEAM_CAL_BY_SPORT.items()) if TEAM_CAL_BY_SPORT else ""))
    step("Learned numbers", learned)

    # 8. disk
    def disk():
        import shutil
        free = shutil.disk_usage(cache_dir()).free / 1e9
        if free < 1:
            raise ValueError(f"only {free:.1f} GB free")
        return f"{free:.0f} GB free"
    step("Disk space", disk, optional=True)

    # 9. problems the app ran into since yesterday
    cutoff = (pd.Timestamp.now(tz="America/Chicago") - pd.Timedelta(hours=24)).strftime("%Y-%m-%d %H:%M")
    recent = [e for e in _ERRORS if e["when"] >= cutoff and e.get("level", "error") == "error"]
    if recent:
        lines.append(f"⚠️ The app hit {len(recent)} error(s) while working in the last 24 h (details below)")

    n_bad = len(problems)
    now_s = pd.Timestamp.now(tz="America/Chicago").strftime("%Y-%m-%d %I:%M %p CT")
    report = [f"PYTHIA HEALTH REPORT — v{VERSION} — {now_s}",
              f"Python {platform.python_version()} · {'Hugging Face' if os.environ.get('SPACE_ID') else 'Colab/local'}"
              f" · data in {data_dir()}", ""] + lines
    if problems or warnings_:
        report += ["", "— DETAILS —"]
        for name, tb in problems + warnings_:
            report += [f"[{name}]", str(tb).strip(), ""]
    if recent:
        report += ["", "— ERRORS WHILE WORKING (last 24 h) —"]
        for e in recent[-15:]:
            report += [f"[{e['when']}] {e['where']}: {e['error']}", e["trace"].strip(), ""]
    text = "\n".join(report)
    try:
        with open(os.path.join(data_dir(), "health_report.txt"), "w", encoding="utf-8") as f:
            f.write(text)
    except Exception:  # noqa: BLE001
        pass
    HEALTH.update(state="done", problems=n_bad + (1 if recent else 0), report=text, when=now_s,
                  summary=("✅ Everything checked out" + (f" ({len(warnings_)} optional extra(s) unavailable — "
                                                                  "see ⚠️ lines)" if warnings_ else "") + "."
                           if not n_bad and not recent else
                           " and ".join(x for x in (f"⚠️ {n_bad} problem(s)" if n_bad else "",
                                                    f"{len(recent)} error(s) while working" if recent else "") if x)
                           + " — copy the report below and send it to Claude."))
    return text


# ----- automatic prop scans: twice a day the app checks Underdog's board on its own (no
# sportsbook credits spent), so every prop gets logged and graded the next day — the props
# side keeps learning even on days you don't open it or don't bet.
AUTO_SCAN_HOURS = (10, 15)      # Central time; the 3 PM one warms everything up for a 4 PM scan
AUTO_SCAN = {"state": "", "last": "", "thread": None, "busy": 0}


def _auto_scan_loop():
    time.sleep(300)
    while True:
        try:
            st = get_settings()
            now_ = pd.Timestamp.now(tz="America/Chicago")
            if st.get("health_check", True) and now_.hour >= 9 and st.get("health_done") != str(now_.date()) \
                    and AUTO_SCAN["busy"] == 0:
                save_settings(health_done=str(now_.date()))
                self_test()
            if st.get("auto_scan", True):
                now = pd.Timestamp.now(tz="America/Chicago")
                done = dict(st.get("auto_scan_done") or {})
                for hr in AUTO_SCAN_HOURS:
                    slot = f"{now.date()} {hr}"
                    if now.hour >= hr and not done.get(slot) and AUTO_SCAN["busy"] == 0:
                        run_auto_scan(st.get("auto_scan_sports") or ["NBA", "NFL"])
                        done = {k: v for k, v in done.items() if k.startswith(str(now.date()))}
                        done[slot] = True
                        save_settings(auto_scan_done=done)
                        break
        except Exception as err:  # noqa: BLE001
            AUTO_SCAN["state"] = f"auto-scan problem: {str(err)[:60]}"
            log_error("automatic scan", err)
        time.sleep(600)


def run_auto_scan(sports=("NBA", "NFL")):
    """Check today's whole board quietly. Logs every prop for tomorrow's grading; leaves your
    Best bets screen alone and spends no sportsbook credits."""
    keep = (_LAST.get("best"), _LAST.get("entries"), _LAST.get("best_saved"))
    AUTO_SCAN["state"] = "running"
    b = None
    try:
        paid = _MKT["credits_left"] is not None and _MKT["credits_left"] >= PAID_PLAN_CREDITS
        b = best_bets(list(sports), None, "", True, 250, deep=False, strictness="Normal",
                      odds_budget=AUTO_SCAN_PAID_BUDGET if paid else 0)
        n = (b or {}).get("scan", {}).get("props_checked", 0) if isinstance(b, dict) else 0
        if isinstance(b, dict):          # ⚡ Quick slips reuse this instead of scanning again
            _LAST["auto_best"] = (b, pd.Timestamp.now(tz="America/Chicago"), tuple(s_.upper() for s_ in sports))
        AUTO_SCAN.update(state="done",
                         last=f"{pd.Timestamp.now(tz='America/Chicago').strftime('%-I:%M %p')} · {n} props logged")
    finally:
        if b is None or _LAST.get("best") is b:     # don't undo a scan you ran meanwhile
            _LAST["best"], _LAST["entries"], _LAST["best_saved"] = keep
        try:
            save_cache()
        except Exception:  # noqa: BLE001
            pass


QUICK_FRESH_MIN = 75      # ⚡ Quick slips reuse a scan this recent instead of running a new one
QUICK_EXTRA_POOL = 18     # strongest picks it hands the slip builder
QUICK_MAX_DEFAULT = 250   # props a Quick slips scan checks unless you raise it or tick "Check every prop"


def _scan_covers(b, max_props):
    """Did scan `b` look at at least `max_props` props (0 = every prop on the board)?"""
    sc = (b or {}).get("scan") or {}
    avail = int(sc.get("props_available") or 0)
    done = int(sc.get("props_todo", sc.get("props_checked") or 0) or 0)
    need = avail if not max_props else min(int(max_props), avail)
    return done >= need


def _checked_note(b):
    sc = (b or {}).get("scan") or {}
    avail, done = int(sc.get("props_available") or 0), int(sc.get("props_todo", sc.get("props_checked") or 0) or 0)
    if not avail:
        return ""
    if done >= avail:
        return f"Checked all {avail} props on the board."
    return (f"Checked {done} of {avail} props on the board — the other {avail - done} weren't looked at. "
            "Tick 'Check every prop' (or raise the slider) to scan them all.")


def quick_day(choice=None, typed=None):
    """The date ⚡ Quick slips builds for: a typed date (YYYY-MM-DD, or 12/8) wins, else Today /
    Tomorrow. Returns 'YYYY-MM-DD', or raises ValueError with a plain-English reason."""
    import re
    typed = str(typed or "").strip()
    if typed:
        try:
            d = pd.Timestamp(typed if re.search(r"\d{4}", typed) else f"{typed}/{_day().year}").normalize()
        except Exception:  # noqa: BLE001
            raise ValueError(f"Couldn't read the date “{typed}” — type it like 2026-12-08.")
        if d.year < _day().year - 1:
            raise ValueError(f"Couldn't read the date “{typed}” — type it like 2026-12-08.")
    else:
        d = _day() + pd.Timedelta(days=1 if str(choice or "").lower().startswith("tomorrow") else 0)
    if d < _day():
        raise ValueError(f"{d.date()} is already over — Quick slips only builds for today or later.")
    return str(d.date())


def _day_word(date):
    d = _day(date)
    if d == _day():
        return "today"
    if d == _day() + pd.Timedelta(days=1):
        return f"tomorrow ({d.strftime('%a %b %-d')})"
    return d.strftime("%a %b %-d")


def _quick_scan(sports, fresh=False, progress=None, date=None, max_props=QUICK_MAX_DEFAULT):
    """Best bets for these sports on `date` (blank = today): the freshest scan of that day from the
    last QUICK_FRESH_MIN minutes (yours or the automatic 10 AM / 4 PM one) if it covers them, else
    a new scan. Returns (result, where it came from)."""
    now = pd.Timestamp.now(tz="America/Chicago")
    today = str(_day(date).date())
    want = {s_.upper() for s_ in sports}
    if not fresh:
        cands = []
        if _LAST.get("best") and _LAST.get("best_saved") is not None:
            b_ = _LAST["best"]
            cands.append((b_, pd.Timestamp(_LAST["best_saved"]), set(((b_.get("scan") or {}).get("sports") or {}))))
        if _LAST.get("auto_best"):
            b_, t_, sp_ = _LAST["auto_best"]
            cands.append((b_, t_, set(sp_)))
        for b_, t_, sp_ in sorted(cands, key=lambda c: c[1], reverse=True):
            age = (now - t_).total_seconds() / 60
            if ((b_.get("scan") or {}).get("date") == today and age <= QUICK_FRESH_MIN and want <= sp_
                    and _scan_covers(b_, max_props)):
                return b_, f"used the scan from {t_.strftime('%-I:%M %p')} ({age:.0f} min ago)"
    keep = (_LAST.get("best"), _LAST.get("entries"), _LAST.get("best_saved"))
    AUTO_SCAN["busy"] += 1
    try:
        b = best_bets(sorted(want), today, "", True, int(max_props or 0), deep=False, strictness="Normal",
                      progress=progress)
    finally:
        AUTO_SCAN["busy"] -= 1
    if isinstance(b, dict):
        _LAST["best_saved"] = now
        threading.Thread(target=save_last_best, daemon=True).start()
    else:
        _LAST["best"], _LAST["entries"], _LAST["best_saved"] = keep
    return b, "fresh scan"


def quick_slips(slot=None, sports=None, fresh=False, progress=None, date=None, max_props=QUICK_MAX_DEFAULT):
    """⚡ One press: scan (or reuse a recent scan), take the highest-rated picks for the day or night
    games, and build Smart slips — no ticking. Uses the starred picks first, then the strongest near
    misses whose chance × payout still clears 55% (that's what you'd pick by hand anyway).
    slot: 'day', 'night' or None for every game left that day. date: 'YYYY-MM-DD' (blank = today),
    so tomorrow's slips can be built tonight. Returns the slip result (or None, why)."""
    sports = list(sports or get_settings().get("auto_scan_sports") or ["NBA", "NFL"])
    b, src = _quick_scan(sports, fresh, progress, date, max_props)
    future = _day(date) > _day()
    if not isinstance(b, dict):
        return None, "The scan didn't finish — try again, or use ⭐ Best bets to see what went wrong."
    f = filter_best(b, None, True, slot)
    starred = [r for r in f["props"] if not r.get("skip")]
    extra = []
    for r in f.get("near_props", []):
        if r.get("skip") or str(r.get("status", "")).lower() in ("out", "doubtful"):
            continue
        if float(r["prob"]) * float(r.get("mult", 1) or 1) >= SMART_LEG_MIN:
            extra.append(r)
    extra.sort(key=lambda r: -float(r["prob"]) * float(r.get("mult", 1) or 1))
    legs = (starred + extra)[:QUICK_EXTRA_POOL]
    dw = _day_word(date)
    when = {"day": f"{dw}'s day games", "night": f"{dw}'s night games"}.get(slot, f"{dw}'s games")
    if dw == "today":
        when = {"day": "day games", "night": "night games"}.get(slot, "today's games")
    if len(legs) < 2:
        if future:
            n_lines = (b.get("scan") or {}).get("props_available", 0)
            return None, (f"Not enough strong picks for {when} yet ({src}, {n_lines} Underdog lines posted so far). "
                          "Underdog posts most lines the morning of the games — try again tomorrow morning.")
        return None, (f"Not enough strong picks for {when} yet ({src}). "
                      + ("Day games may have started — try 🌙 Night." if slot == "day" else
                         "Lines may not be posted yet — try again closer to tip-off."))
    res = build_smart(legs)
    res["slot"] = slot or ladder_slot(legs)
    res["notes"].insert(0, f"⚡ Quick slips for {when}: {len(starred)} starred pick(s) + {len(legs) - len(starred)} "
                           f"of the strongest near misses ({src}).")
    if _checked_note(b):
        res["notes"].insert(1, _checked_note(b))
    if future:
        res["notes"].insert(1, "📅 Built ahead of time: injuries and lines can change overnight — "
                               "run 📒 My picks → ⏱️ Pre-game check before you place these.")
    _LAST["ladder"] = res
    _LAST["ladders"] = None
    if res.get("slips"):
        save_ladder_store(res, keep_entries=True)   # so the pre-game check can re-check them
    return res, ""


GRADE_EVERY_HOURS = 2
_RECENT = {}             # props worked out recently: reused by the next scan if nothing changed
RECENT_MINUTES = 45
_GRADER = {"thread": None, "last": ""}


def _grade_loop():
    """Grade finished picks (yours, the model's and every checked prop) every couple of hours
    while the app is open — no button needed."""
    time.sleep(90)            # let the warm-up go first
    while True:
        try:
            grade_picks(verbose=False)        # (no stdout capture here: it isn't thread-safe)
            grade_shadow()
            _GRADER["last"] = pd.Timestamp.now(tz="America/Chicago").strftime("%-I:%M %p")
        except Exception as err:  # noqa: BLE001
            log_error("automatic grading", err)
        time.sleep(GRADE_EVERY_HOURS * 3600)


def start_warm_up():
    sports = get_settings().get("warm_sports") or ["NBA", "NFL"]
    if _hosted_sync() and (_RCACHE["thread"] is None or not _RCACHE["thread"].is_alive()):
        _RCACHE["thread"] = threading.Thread(target=_remote_cache_loop, daemon=True)
        _RCACHE["thread"].start()
    if AUTO_SCAN["thread"] is None or not AUTO_SCAN["thread"].is_alive():
        AUTO_SCAN["thread"] = threading.Thread(target=_auto_scan_loop, daemon=True)
        AUTO_SCAN["thread"].start()
    if _GRADER["thread"] is None or not _GRADER["thread"].is_alive():
        _GRADER["thread"] = threading.Thread(target=_grade_loop, daemon=True)
        _GRADER["thread"].start()
    if WARM["state"] == "running":
        return
    threading.Thread(target=warm_up, args=(tuple(sports),), daemon=True).start()


# ========================================================== BEST BETS =====

UD_STAT_MAP = {
    "points": "PTS", "rebounds": "REB", "assists": "AST", "three_points_made": "3PM",
    "pts_rebs_asts": "PRA", "pts_rebs": "PR", "pts_asts": "PA", "rebs_asts": "RA",
    "steals": "STL", "blocks": "BLK", "turnovers": "TOV", "blks_stls": "STOCKS",
    "passing_yds": "PASS_YDS", "passing_tds": "PASS_TD", "passing_att": "PASS_ATT",
    "passing_comps": "COMP", "passing_ints": "INT", "rushing_yds": "RUSH_YDS",
    "rushing_att": "RUSH_ATT", "rushing_tds": "RUSH_TD", "receiving_yds": "REC_YDS",
    "receptions": "REC", "receiving_tds": "REC_TD", "rush_rec_yds": "RUSH_REC_YDS",
    "pass_rush_yds": "PASS_RUSH_YDS",
}


# =================================================== MARKET CHECK (odds) =====
# Two free outside opinions on every prop, plus real sportsbook lines for games:
#
#  * Sportsbooks via The Odds API (free key, 500 credits a month: the-odds-api.com).
#    Game lines (spread/total/moneyline from ~10 books) cost 3 credits per sport and
#    are kept 6 hours. Player props cost 1 credit per stat per game, so Best bets only
#    buys them for the strongest candidates, up to your per-run budget (Settings).
#    Book odds have the vig removed and are averaged; the result gets BOOK_WEIGHT of
#    the vote on a prop's final chance. Sportsbooks are the sharpest free signal there is.
#  * PrizePicks' public board (no key, may be blocked like Underdog's): if PrizePicks
#    has a different line for the same prop, that's a strong hint one site is soft.
#    It gets PP_WEIGHT of the vote (a line with no odds says less than priced odds).

ODDS_API = "https://api.the-odds-api.com/v4"
ODDS_SPORT = {"NBA": "basketball_nba", "NFL": "americanfootball_nfl",
              "CFB": "americanfootball_ncaaf", "CBB": "basketball_ncaab"}
_BB_MARKETS = {"PTS": "player_points", "REB": "player_rebounds", "AST": "player_assists",
               "3PM": "player_threes", "PRA": "player_points_rebounds_assists",
               "PR": "player_points_rebounds", "PA": "player_points_assists",
               "RA": "player_rebounds_assists", "STL": "player_steals", "BLK": "player_blocks",
               "TOV": "player_turnovers", "STOCKS": "player_blocks_steals"}
_FB_MARKETS = {"PASS_YDS": "player_pass_yds", "PASS_TD": "player_pass_tds",
               "PASS_ATT": "player_pass_attempts", "COMP": "player_pass_completions",
               "INT": "player_pass_interceptions", "RUSH_YDS": "player_rush_yds",
               "RUSH_ATT": "player_rush_attempts", "REC_YDS": "player_reception_yds",
               "REC": "player_receptions", "RUSH_REC_YDS": "player_rush_reception_yds",
               "PASS_RUSH_YDS": "player_pass_rush_yds"}
ODDS_MARKET = {"NBA": _BB_MARKETS, "CBB": _BB_MARKETS, "NFL": _FB_MARKETS, "CFB": _FB_MARKETS}
BOOK_WEIGHT = 0.50        # share of a prop's final chance given to the sportsbooks (2+ books)
BOOK_WEIGHT_ONE = 0.30    # ... when only one book has it
PP_WEIGHT = 0.20          # share given to a PrizePicks line when no sportsbook has the prop
# SHARP BOOKS — the ones professional bettors bet into. Their lines move first and are the hardest
# to beat, so they count for more in every consensus than the big recreational books do.
SHARP_WEIGHT = {"pinnacle": 3.0, "circasports": 3.0, "betonlineag": 2.0, "novig": 2.0, "prophetx": 2.0,
                "fanduel": 1.5}
SHARP_BONUS = 0.10        # the markets get this much more of the vote when a sharp book has the prop
BLEND_CAP = 0.75          # ...and never more than this (the model always keeps a quarter)
BLEND_SHRINK = 150        # graded props with odds before the learned model-vs-market split is half-trusted
# Up to 10 books per call costs the same as one region, so we pick WHICH 10 instead of taking
# whatever the US region has (that was mostly recreational books).
GAME_BOOKS = "pinnacle,circasports,betonlineag,lowvig,novig,prophetx,draftkings,fanduel,williamhill_us,betmgm"
PROP_BOOKS = "pinnacle,betonlineag,fanduel,draftkings,williamhill_us,betmgm,fanatics,novig,prizepicks,underdog"
DFS_BOOKS = {"prizepicks", "underdog", "pick6", "parlayplay", "dabble_us_dfs"}   # pick'em sites: lines, not odds
HIST_BUDGET = 1500        # most credits one "backfill sharp odds" run may spend (historical odds are pricey)
ODDS_CREDITS_PER_RUN = 10 # default prop budget per Best bets run (change in Settings)
PAID_PLAN_CREDITS = 3000  # with this many credits left (a paid plan), scans check far more props:
PAID_BUDGET_PER_RUN = 150 # ... up to this many credits per scan, every candidate at 52%+
AUTO_SCAN_PAID_BUDGET = 60  # and the automatic scans buy odds too (free plan: they never do)

PP_LEAGUE = {"NBA": 7, "NFL": 9, "CFB": 15, "CBB": 20}
PP_STAT_MAP = {
    "points": "PTS", "rebounds": "REB", "assists": "AST", "3-pt made": "3PM", "3-pointers made": "3PM",
    "pts+rebs+asts": "PRA", "pts+rebs": "PR", "pts+asts": "PA", "rebs+asts": "RA",
    "steals": "STL", "blocked shots": "BLK", "blocks": "BLK", "turnovers": "TOV", "blks+stls": "STOCKS",
    "pass yards": "PASS_YDS", "pass tds": "PASS_TD", "pass attempts": "PASS_ATT",
    "pass completions": "COMP", "interceptions": "INT", "int": "INT", "rush yards": "RUSH_YDS",
    "rush attempts": "RUSH_ATT", "receiving yards": "REC_YDS", "receptions": "REC",
    "rush+rec yds": "RUSH_REC_YDS", "pass+rush yds": "PASS_RUSH_YDS",
}

_MKT = {"props": {}, "pp": {}, "pp_loaded": {}, "games": {}, "events": {},
        "credits_left": None, "credits_used": None, "spent_run": 0, "errors": []}
_MKT_LOCK = threading.Lock()
_PP_LOCK = threading.Lock()


def _norm_name(n):
    import re
    n = str(n or "").lower().replace(".", "").replace("'", "").replace("’", "")
    n = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", n)
    return " ".join(n.replace("-", " ").split())


def odds_key():
    return (os.environ.get("ODDS_API_KEY") or get_settings().get("odds_api_key") or "").strip()


def _odds_get(path, params, ttl_hours, cache_only=False):
    """One call to The Odds API, cached on disk. Records the credits left. cache_only: only
    reuse odds bought earlier today (up to 12 h old) — never spends a credit."""
    import requests
    key = odds_key()
    if not key:
        raise RuntimeError("no Odds API key")
    if cache_only:
        ck0 = hashlib.md5((path + json.dumps(params, sort_keys=True)).encode()).hexdigest()
        cp0 = os.path.join(cache_dir(), "odds_" + ck0 + ".json")
        if os.path.exists(cp0) and time.time() - os.path.getmtime(cp0) < 12 * 3600:
            with open(cp0) as f:
                return json.load(f)
        raise RuntimeError("not bought earlier")
    if _MKT.get("out"):
        raise RuntimeError(_MKT["out"])
    ck = hashlib.md5((path + json.dumps(params, sort_keys=True)).encode()).hexdigest()
    cpath = os.path.join(cache_dir(), "odds_" + ck + ".json")
    if os.path.exists(cpath) and time.time() - os.path.getmtime(cpath) < ttl_hours * 3600:
        with open(cpath) as f:
            return json.load(f)
    left0 = _MKT["credits_left"]
    if left0 is not None and left0 <= 0 and not path.endswith("/events"):
        _MKT["out"] = "out of sportsbook credits for this month — using the model alone until they reset"
        raise RuntimeError(_MKT["out"])
    with _HTTP_SLOTS:
        r = requests.get(ODDS_API + path, params=dict(params, apiKey=key), timeout=30)
    left, used = r.headers.get("x-requests-remaining"), r.headers.get("x-requests-used")
    with _MKT_LOCK:
        if left is not None:
            _MKT["credits_left"] = int(float(left))
            _MKT["credits_used"] = int(float(used or 0))
        _MKT["spent_run"] += int(float(r.headers.get("x-requests-last") or 0))
    if r.status_code == 401:
        msg = "the Odds API key was rejected — check it in Settings (or this month's credits are used up)"
        if "quota" in r.text.lower() or "usage" in r.text.lower():
            msg = "out of sportsbook credits for this month — using the model alone until they reset"
        _MKT["out"] = msg
        raise RuntimeError(msg)
    if r.status_code == 429:
        raise RuntimeError("the odds site is busy (too many requests) — try again in a minute")
    if r.status_code == 422:
        raise RuntimeError("market not offered")
    r.raise_for_status()
    data = r.json()
    with open(cpath + ".tmp", "w") as f:
        json.dump(data, f)
    os.replace(cpath + ".tmp", cpath)
    return data


def _book_w(key):
    """How much one book counts in a consensus (sharp books count more)."""
    return SHARP_WEIGHT.get(str(key or "").lower(), 1.0)


def _wmedian(vals, wts):
    """Weighted median — the middle line once sharp books count extra."""
    if not vals:
        return np.nan
    o = np.argsort(vals)
    v, w = np.asarray(vals, float)[o], np.asarray(wts, float)[o]
    c = np.cumsum(w)
    return float(v[np.searchsorted(c, c[-1] / 2.0)])


def _devig(p1, p2):
    a, b = _american_to_prob(p1), _american_to_prob(p2)
    if np.isnan(a) or np.isnan(b) or a + b <= 0:
        return np.nan
    return a / (a + b)


def _match_espn_game(sport, ev):
    """The ESPN game (from today's scoreboard) that an Odds API event is."""
    when = pd.Timestamp(ev.get("commence_time")).tz_convert("America/New_York").tz_localize(None).normalize()
    try:
        games = [g for g in (_parse_event(e) for e in espn_scoreboard(sport, when)) if g]
    except Exception:  # noqa: BLE001
        return None
    hn, an = _norm_name(ev.get("home_team")), _norm_name(ev.get("away_team"))

    def same(t, n):
        names = [_norm_name(t["name"]), _norm_name(t["location"]), _norm_name(t["short"])]
        return n in names or (names[0] and (names[0] in n or n in names[0]))
    for g in games:
        if same(g["home"], hn) and same(g["away"], an):
            return g
    for g in games:   # neutral sites sometimes list home/away the other way
        if same(g["home"], an) and same(g["away"], hn):
            return g
    return None


ODDS_RESERVE = 6   # never spend the last few credits on props — keeps game lines working


def credits_left():
    return _MKT["credits_left"]


def book_game_lines(sport):
    """Consensus spread / total / moneyline across sportsbooks for upcoming games,
    keyed by ESPN game id. 3 credits per sport, kept 6 hours."""
    if not odds_key() or sport not in ODDS_SPORT:
        return {}
    k = ("games", sport)
    if k in _MKT["games"] and time.time() - _MKT["games"][k][0] < 1800:
        return _MKT["games"][k][1]
    data = _odds_get(f"/sports/{ODDS_SPORT[sport]}/odds",
                     {"bookmakers": GAME_BOOKS, "markets": "h2h,spreads,totals", "oddsFormat": "american"}, ttl_hours=6)
    out = {}
    for ev in data or []:
        g = _match_espn_game(sport, ev)
        if not g:
            continue
        home, away = ev.get("home_team"), ev.get("away_team")
        flip = _norm_name(home) != _norm_name(g["home"]["name"]) and _norm_name(away) == _norm_name(g["home"]["name"])
        spreads, totals, mls, best = [], [], [], {}
        sw, tw, mw, sharp_names = [], [], [], []
        sh_s, sh_t, sh_m = [], [], []
        for bk in ev.get("bookmakers", []) or []:
            title = bk.get("title") or bk.get("key")
            bw = _book_w(bk.get("key"))
            if bw >= 2 and title not in sharp_names:
                sharp_names.append(title)
            for mk in bk.get("markets", []) or []:
                oc = {o.get("name"): o for o in mk.get("outcomes", []) or []}
                if mk.get("key") == "spreads" and home in oc and away in oc:
                    pt = _num(oc[home].get("point"))
                    if not np.isnan(pt):
                        spreads.append(-pt if flip else pt)
                        sw.append(bw)
                        if bw >= 2:
                            sh_s.append(-pt if flip else pt)
                        for side, name in (("home", home), ("away", away)):
                            o = oc[name]
                            cur = best.get(("spread", side))
                            val = (_num(o.get("point")), _num(o.get("price")))
                            if cur is None or val > cur[0]:
                                best[("spread", side)] = (val, title)
                elif mk.get("key") == "totals" and "Over" in oc and "Under" in oc:
                    pt = _num(oc["Over"].get("point"))
                    if not np.isnan(pt):
                        totals.append(pt)
                        tw.append(bw)
                        if bw >= 2:
                            sh_t.append(pt)
                elif mk.get("key") == "h2h" and home in oc and away in oc:
                    p = _devig(oc[home].get("price"), oc[away].get("price"))
                    if not np.isnan(p):
                        mls.append(1 - p if flip else p)
                        mw.append(bw)
                        if bw >= 2:
                            sh_m.append(1 - p if flip else p)
        if not (spreads or totals or mls):
            continue
        out[g["id"]] = {"home_spread": _wmedian(spreads, sw),
                        "total_line": _wmedian(totals, tw),
                        "p_home_win": float(np.average(mls, weights=mw)) if mls else np.nan,
                        "n_books": len(ev.get("bookmakers", []) or []),
                        "sharp": {"books": sharp_names,
                                  "home_spread": float(np.median(sh_s)) if sh_s else np.nan,
                                  "total_line": float(np.median(sh_t)) if sh_t else np.nan,
                                  "p_home_win": float(np.mean(sh_m)) if sh_m else np.nan,
                                  # the recreational books' middle, to spot where the sharps disagree
                                  "rec_spread": float(np.median([x for x, w_ in zip(spreads, sw) if w_ < 2]))
                                  if any(w_ < 2 for w_ in sw) else np.nan},
                        "best": {f"{m}_{s}": {"point": v[0][0], "price": v[0][1], "book": v[1]}
                                 for (m, s), v in best.items()}}
    _MKT["games"][k] = (time.time(), out)
    return out


def _prob_to_american(p):
    p = min(max(float(p), 0.01), 0.99)
    return -100 * p / (1 - p) if p >= 0.5 else 100 * (1 - p) / p


def apply_book_lines(sport, games):
    """Swap ESPN's single-book lines for the sportsbook consensus when available."""
    if not odds_key():
        return games
    try:
        lines = book_game_lines(sport)
    except Exception as err:  # noqa: BLE001
        _MKT["errors"].append(f"{sport} game lines: {str(err)[:80]}")
        return games
    for g in games:
        b = lines.get(g["id"])
        if not b:
            continue
        g["espn_lines"] = {k: g.get(k) for k in ("home_spread", "total_line", "home_ml", "away_ml")}
        if not np.isnan(b["home_spread"]):
            g["home_spread"] = b["home_spread"]
        if not np.isnan(b["total_line"]):
            g["total_line"] = b["total_line"]
        if not np.isnan(b["p_home_win"]):     # consensus no-vig win chance, as fair odds
            g["home_ml"], g["away_ml"] = _prob_to_american(b["p_home_win"]), _prob_to_american(1 - b["p_home_win"])
        g["books"] = b
    return games


def odds_events(sport):
    """Upcoming events on The Odds API (free — costs no credits)."""
    k = ("events", sport)
    if k in _MKT["events"] and time.time() - _MKT["events"][k][0] < 1800:
        return _MKT["events"][k][1]
    evs = _odds_get(f"/sports/{ODDS_SPORT[sport]}/events", {}, ttl_hours=1) or []
    _MKT["events"][k] = (time.time(), evs)
    return evs


def _event_for_team(sport, team_name, game_date):
    t = _norm_name(team_name)
    if not t:
        return None
    for ev in odds_events(sport):
        day = pd.Timestamp(ev.get("commence_time")).tz_convert("America/New_York").tz_localize(None).normalize()
        if game_date is not None and day != pd.Timestamp(game_date).normalize():
            continue
        for side in ("home_team", "away_team"):
            n = _norm_name(ev.get(side))
            if n == t or (len(t) > 3 and (t in n or n in t)):
                return ev
    return None


def _parse_prop_books(data, want):
    """{market: {player: [one row per book]}} from an event-odds answer (live or historical)."""
    got = {m: {} for m in want}
    for bk in (data or {}).get("bookmakers", []) or []:
        title = bk.get("title") or bk.get("key")
        bkey = str(bk.get("key") or "").lower()
        dfs = bkey in DFS_BOOKS
        for mk in bk.get("markets", []) or []:
            if mk.get("key") not in got:
                continue
            pairs = {}
            for o in mk.get("outcomes", []) or []:
                who = _norm_name(o.get("description"))
                pairs.setdefault((who, _num(o.get("point"))), {})[o.get("name")] = _num(o.get("price"))
            for (who, pt), sides in pairs.items():
                if np.isnan(pt):
                    continue
                if dfs:      # pick'em sites: keep the LINE only (their "odds" are just payout tiers)
                    got[mk["key"]].setdefault(who, []).append(
                        {"book": title, "key": bkey, "point": pt, "over": np.nan, "under": np.nan,
                         "p_over": np.nan, "dfs": True, "w": 0.0})
                elif "Over" in sides and "Under" in sides:
                    got[mk["key"]].setdefault(who, []).append(
                        {"book": title, "key": bkey, "point": pt, "over": sides["Over"], "under": sides["Under"],
                         "p_over": _devig(sides["Over"], sides["Under"]), "w": _book_w(bkey)})
    return got


def fetch_book_props(sport, team_name, game_date, stats, budget=None, cache_only=False):
    """Buy sportsbook prop odds for one game (1 credit per stat). Returns credits spent."""
    if not odds_key() or sport not in ODDS_SPORT:
        return 0
    ev = _event_for_team(sport, team_name, game_date)
    if not ev:
        return 0
    want = [ODDS_MARKET[sport][s] for s in stats if s in ODDS_MARKET[sport]]
    want = [m for m in dict.fromkeys(want) if (ev["id"], m) not in _MKT["props"]]
    if budget is not None:
        want = want[:max(0, int(budget))]
    if not want:
        return 0
    before = _MKT["spent_run"]
    try:
        data = _odds_get(f"/sports/{ODDS_SPORT[sport]}/events/{ev['id']}/odds",
                         {"bookmakers": PROP_BOOKS, "markets": ",".join(want), "oddsFormat": "american"}, ttl_hours=1,
                         cache_only=cache_only)
    except RuntimeError as err:
        if cache_only:
            return 0
        _MKT["errors"].append(f"{sport} props: {str(err)[:80]}")
        for m in want:
            _MKT["props"][(ev["id"], m)] = {}
        return _MKT["spent_run"] - before
    got = _parse_prop_books(data, want)
    for m, v in got.items():
        _MKT["props"][(ev["id"], m)] = v
        _MKT["props"][("team", sport, _norm_name(ev.get("home_team")), m)] = v
        snap_save(game_date, "odds_props", {f"{sport}|{_norm_name(ev.get('home_team'))}|{m}": v,
                                            f"{sport}|{_norm_name(ev.get('away_team'))}|{m}": v})
        _MKT["props"][("team", sport, _norm_name(ev.get("away_team")), m)] = v
    return _MKT["spent_run"] - before


def _hist_iso(ts):
    return pd.Timestamp(ts).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def backfill_sharp_odds(budget=None, progress=None):
    """Buy the sportsbooks' odds from SHORTLY BEFORE each game for props the app already graded
    but had no sportsbook read on (The Odds API's historical odds — paid plans only). That gives
    the model-vs-market learning real data right away instead of waiting weeks.
    Cost: 1 credit per game day + 10 per stat per game. Stops at `budget`."""
    if not odds_key():
        return "Add your Odds API key first (Settings → Sportsbook odds)."
    budget = int(budget or HIST_BUDGET)
    left = _MKT.get("credits_left")
    if left is not None and left < budget + 500:
        budget = max(0, left - 500)
    if budget < 11:
        return "Not enough credits left this month to backfill (it keeps 500 in reserve)."
    sh = load_shadow()
    todo = sh[sh["result"].isin(["WIN", "LOSS"]) & (sh["mkt_p"] == "") & sh["sport"].isin(list(ODDS_SPORT))
              & (sh["game_id"] != "") & (sh["game_date"] >= "2023-05-04")]
    todo = todo[todo.apply(lambda r: r["stat"] in ODDS_MARKET.get(r["sport"], {}), axis=1)] if len(todo) else todo
    if todo.empty:
        return "Nothing to backfill — every graded prop already has a sportsbook read (or none can have one)."
    spent0, filled, games_done, skipped = _MKT["spent_run"], {}, 0, 0
    days = sorted(todo.groupby(["sport", "game_date"]).groups.keys(), key=lambda k: k[1], reverse=True)
    for n_day, (sport, gd) in enumerate(days):
        if _MKT["spent_run"] - spent0 + 11 > budget:
            break
        if progress:
            progress(n_day / max(len(days), 1), f"{sport} {gd}")
        rows = todo[(todo["sport"] == sport) & (todo["game_date"] == gd)]
        noon = pd.Timestamp(gd + " 11:00").tz_localize("America/New_York")
        try:
            evs = (_odds_get(f"/historical/sports/{ODDS_SPORT[sport]}/events", {"date": _hist_iso(noon)},
                             ttl_hours=24 * 365) or {}).get("data") or []
        except RuntimeError as err:
            if "not offered" in str(err) or "401" in str(err) or _MKT.get("out"):
                return f"Stopped: {err}. (Historical odds need a paid Odds API plan.)"
            continue
        for ev in evs:
            g = _match_espn_game(sport, ev)
            if not g:
                continue
            mine = rows[rows["game_id"] == str(g["id"])]
            if mine.empty:
                continue
            want = list(dict.fromkeys(ODDS_MARKET[sport][st] for st in mine["stat"]))
            if _MKT["spent_run"] - spent0 + 10 * len(want) > budget:
                skipped += 1
                continue
            when = pd.Timestamp(ev["commence_time"]) - pd.Timedelta(minutes=45)
            try:
                data = (_odds_get(f"/historical/sports/{ODDS_SPORT[sport]}/events/{ev['id']}/odds",
                                  {"date": _hist_iso(when), "bookmakers": PROP_BOOKS, "markets": ",".join(want),
                                   "oddsFormat": "american"}, ttl_hours=24 * 365) or {}).get("data") or {}
            except RuntimeError:
                continue
            games_done += 1
            got = _parse_prop_books(data, want)
            for i, r in mine.iterrows():
                tbl = got.get(ODDS_MARKET[sport][r["stat"]]) or {}
                who = _norm_name(r["player"])
                bks = tbl.get(who)
                if bks is None:
                    parts = who.split()
                    bks = next((v for k, v in tbl.items() if parts and k.split() and k.split()[-1] == parts[-1]
                                and k.split()[0][:1] == parts[0][:1]), None)
                bks = [b for b in (bks or []) if not b.get("dfs") and not np.isnan(b["p_over"])]
                if not bks:
                    continue
                L = float(r["line"])
                sd = _num(r.get("sd"))
                if np.isnan(sd) or sd <= 0:
                    sd = 0.3 * abs(L) + 1.0          # rough spread when the old row didn't save one
                mus = [b["point"] + norm.ppf(min(max(b["p_over"], 0.02), 0.98)) * sd for b in bks]
                mu = float(np.average(mus, weights=[b.get("w", 1.0) for b in bks]))
                filled[(sport, r["player"], r["stat"], r["line"], gd)] = round(
                    float(np.clip(1 - norm.cdf((L - mu) / sd), 0.02, 0.98)), 4)
    if filled:
        with _LOCK:
            cur = load_shadow()
            keys = list(zip(cur["sport"], cur["player"], cur["stat"], cur["line"], cur["game_date"]))
            for i, k in enumerate(keys):
                if k in filled and cur.iat[i, cur.columns.get_loc("mkt_p")] == "":
                    cur.iat[i, cur.columns.get_loc("mkt_p")] = str(filled[k])
            cur.to_csv(shadow_path(), index=False)
            _mark_dirty()
        _EDGE["date"] = None
        try:
            save_settings(edge_stats={})
        except Exception:  # noqa: BLE001
            pass
    spent = _MKT["spent_run"] - spent0
    more = len(todo) - len(filled)
    return (f"✅ Backfilled sportsbook odds for {len(filled)} graded props across {games_done} games — "
            f"{spent} credits.\n\n" + blend_status()
            + (f"\n\n{more} graded props still have no sportsbook read (books didn't list them, or the budget ran "
               "out — run it again to continue)." if more else ""))


def blend_status():
    """Plain-English line on what the model-vs-market learning has found."""
    sh = load_shadow()
    n_mk = int(((sh["mkt_p"] != "") & sh["result"].isin(["WIN", "LOSS"])).sum())
    b = (_edge_stats().get("blend") or {}).get("ALL")
    if not b:
        return (f"Model vs sportsbooks: {n_mk} graded props have both chances saved — it starts learning the "
                f"split at 50 (until then sportsbooks get {BOOK_WEIGHT:.0%} of the vote, +{SHARP_BONUS:.0%} "
                "when a sharp book like Pinnacle has the prop).")
    who = "the sportsbooks" if b["market_loss"] < b["model_loss"] else "the model"
    return (f"Model vs sportsbooks: on {b['n']} graded props, {who} called it better. Best split on that data: "
            f"books {b['best']:.0%}; using {b['w']:.0%} (pulled toward {BOOK_WEIGHT:.0%} until there's more data).")


def prizepicks_board(sport):
    """PrizePicks' public board for one sport → {(name, stat): line}. Best effort."""
    if sport in _MKT["pp_loaded"] and time.time() - _MKT["pp_loaded"][sport] < 900:
        return _MKT["pp"].get(sport, {})
    with _PP_LOCK:
        if sport in _MKT["pp_loaded"] and time.time() - _MKT["pp_loaded"][sport] < 900:
            return _MKT["pp"].get(sport, {})
        out = _load_prizepicks(sport)
        _MKT["pp"][sport] = out
        _MKT["pp_loaded"][sport] = time.time()
        return out


def _load_prizepicks(sport):
    out = {}
    try:
        data = _get_json("https://api.prizepicks.com/projections",
                         {"league_id": PP_LEAGUE[sport], "per_page": 1000, "single_stat": "true"},
                         headers={"Accept": "application/json", "Referer": "https://app.prizepicks.com/"},
                         ttl_hours=0.25, tries=1)
    except Exception as err:  # noqa: BLE001
        _MKT["errors"].append(f"PrizePicks {sport}: {str(err)[:60]}")
        return {}
    people = {p.get("id"): (p.get("attributes") or {}) for p in data.get("included", []) or []
              if p.get("type") in ("new_player", "player")}
    for pr in data.get("data", []) or []:
        a = pr.get("attributes") or {}
        if str(a.get("odds_type") or "standard") != "standard" or a.get("status") not in (None, "pre_game"):
            continue
        stat = PP_STAT_MAP.get(str(a.get("stat_type") or "").lower())
        rel = ((pr.get("relationships") or {}).get("new_player") or {}).get("data") or {}
        who = people.get(rel.get("id"), {}).get("name") or people.get(rel.get("id"), {}).get("display_name")
        line = _num(a.get("line_score"))
        if stat and who and not np.isnan(line):
            out[(_norm_name(who), stat)] = line
    return out


def market_view(sport, player, stat, line, sd, team_name=None, game_date=None):
    """What the outside markets say about OVER `line`, or None. Uses only odds already
    bought (never spends credits) and the free PrizePicks board."""
    store = _MKT["props"]
    if _replaying():      # the odds as bought THAT day (saved then) — never today's
        snap = snap_load(getattr(_REPLAY, "date", None), "odds_props")
        store = {("team",) + tuple(k.split("|", 2)): v for k, v in snap.items()}
    who = _norm_name(player)
    sd = max(float(sd or 0), 0.5)
    books, dfs_rows = [], []
    mkey = ODDS_MARKET.get(sport, {}).get(stat)
    if mkey and team_name:
        tbl = store.get(("team", sport, _norm_name(team_name), mkey))
        if tbl is None:   # try a loose team match
            for k_, v_ in list(store.items()):
                if k_[0] == "team" and k_[1] == sport and k_[3] == mkey and len(_norm_name(team_name)) > 3 \
                        and (_norm_name(team_name) in k_[2] or k_[2] in _norm_name(team_name)):
                    tbl = v_
                    break
        if tbl:
            rows = tbl.get(who)
            if rows is None:   # last name + first initial
                parts = who.split()
                for n_, v_ in tbl.items():
                    np_ = n_.split()
                    if parts and np_ and np_[-1] == parts[-1] and np_[0][:1] == parts[0][:1]:
                        rows = v_
                        break
            dfs_rows = [b for b in (rows or []) if b.get("dfs")]
            books = [b for b in (rows or []) if not b.get("dfs") and not np.isnan(b["p_over"])]
    pp_line = None
    try:
        pp_line = None if _replaying() else prizepicks_board(sport).get((who, stat))
    except Exception:  # noqa: BLE001
        pass
    if pp_line is None:   # PrizePicks blocks servers — but the odds feed carries its lines too
        pp_line = next((b["point"] for b in dfs_rows if b.get("key") == "prizepicks"), None)
    ud_feed = next((b["point"] for b in dfs_rows if b.get("key") == "underdog"), None)
    if not books and pp_line is None:
        return None
    # each book's no-vig odds -> the middle of the outcome it implies -> chance at OUR line
    mus = [b["point"] + norm.ppf(min(max(b["p_over"], 0.02), 0.98)) * sd for b in books]
    sharp = [b["book"] for b in books if b.get("w", 1.0) >= 2]
    if books:
        mu = float(np.average(mus, weights=[b.get("w", 1.0) for b in books]))
        base = blend_weight(sport)
        w = base if len(books) >= 2 else base * BOOK_WEIGHT_ONE / BOOK_WEIGHT
        if sharp:
            w = min(BLEND_CAP, w + SHARP_BONUS)
        src = f"{len(books)} sportsbook{'s' if len(books) > 1 else ''}" + (f" incl. {sharp[0]}" if sharp else "")
    else:
        mu, w, src = float(pp_line), PP_WEIGHT, "PrizePicks line"
    p_over = float(1 - norm.cdf((line - mu) / sd))
    pts = sorted({b["point"] for b in books})
    return {"p_over": p_over, "mu": mu, "w": w, "source": src, "n_books": len(books),
            "sharp": sharp, "ud_feed": ud_feed, "book_lines": pts, "books": books[:12], "pp_line": pp_line,
            "best_over": max(books, key=lambda b: b["over"], default=None),
            "best_under": max(books, key=lambda b: b["under"], default=None)}


def key_status(env_name, settings_name, label):
    """Is a key saved, and will it survive a restart?"""
    env_v = (os.environ.get(env_name) or "").strip()
    saved = (get_settings().get(settings_name) or "").strip()
    secret = bool(env_v) and env_v != saved
    v = env_v or saved
    if not v:
        return f"⚪ {label}: not saved yet."
    if secret:
        return f"✅ {label}: saved as a Space secret (…{v[-4:]}) — permanent."
    if os.environ.get("SPACE_ID"):
        keep = ("kept through restarts by your online backup" if _sync_cfg()
                else "⚠️ will be LOST when the Space restarts — add it as a Space secret named "
                     f"{env_name}, or fix the online backup")
        return f"✅ {label}: saved (…{v[-4:]}) — {keep}."
    where = "your Google Drive" if "/content/drive/" in os.path.abspath(data_dir()) else "this session only"
    return f"✅ {label}: saved (…{v[-4:]}) in {where}."


def market_status():
    """One line for the Settings tab and the data check."""
    if not odds_key():
        return "Sportsbook odds: off — add a free key from the-odds-api.com in Settings."
    if _MKT.get("out"):
        return f"Sportsbook odds: paused — {_MKT['out']}."
    left = _MKT["credits_left"]
    return (key_status("ODDS_API_KEY", "odds_api_key", "Sportsbook odds key")
            + " The key box stays blank for privacy — only paste again to change it.\n\n"
            "Sportsbook odds: on" + (f" · {left} credits left this month" if left is not None else "")
            + (f" · last problem: {_MKT['errors'][-1]}" if _MKT["errors"] else ""))


def underdog_board(sports=None, date=None):
    """Today's Underdog pick'em lines. Underdog doesn't publish an official free API;
    this reads the public feed their site uses, which may be blocked or change."""
    data, errs = None, []
    for url in ("https://api.underdogfantasy.com/beta/v6/over_under_lines",
                "https://api.underdogfantasy.com/beta/v5/over_under_lines",
                "https://api.underdogfantasy.com/v1/over_under_lines"):
        try:
            data = _get_json(url, ttl_hours=0.25)
            break
        except RuntimeError as err:
            errs.append(str(err)[:60])
    if not data:
        raise RuntimeError("Couldn't load Underdog's board from here — paste the lines you want checked instead.")
    players = {p.get("id"): p for p in data.get("players", []) or []}
    apps = {a.get("id"): a for a in data.get("appearances", []) or []}
    games = {g.get("id"): g for g in (data.get("games", []) or []) + (data.get("solo_games", []) or [])}
    ous = {o.get("id"): o for o in data.get("over_unders", []) or []}
    teams = {t.get("id"): t for t in data.get("teams", []) or []}
    when = _day(date)
    rows, skipped = [], 0
    for ln in data.get("over_under_lines", []) or []:
        if ln.get("status") not in (None, "active"):
            continue
        ou = ln.get("over_under") or ous.get(ln.get("over_under_id")) or {}
        ast = ou.get("appearance_stat") or {}
        app = apps.get(ast.get("appearance_id")) or {}
        pl = players.get(app.get("player_id")) or {}
        sport = str(pl.get("sport_id") or "").upper()
        stat = UD_STAT_MAP.get(ast.get("stat"))
        if sport not in SPORTS or not stat or (sports and sport not in sports):
            continue
        game = games.get(app.get("match_id")) or {}
        start = game.get("scheduled_at")
        if start:
            day = pd.Timestamp(start).tz_convert("America/New_York").tz_localize(None).normalize()
            if day != when:
                continue
        school = ""
        if sport in ("CFB", "CBB"):
            t = teams.get(app.get("team_id") or pl.get("team_id")) or {}
            school = t.get("name") or t.get("market") or ""
            if not school:
                skipped += 1
                continue
        mult = {o.get("choice"): _num(o.get("payout_multiplier")) for o in ln.get("options", []) or []}
        rows.append({"sport": sport, "player": f"{pl.get('first_name', '')} {pl.get('last_name', '')}".strip(),
                     "stat": stat, "line": _num(ln.get("stat_value")), "team": school,
                     "mult_over": mult.get("higher") if mult.get("higher") == mult.get("higher") else None,
                     "mult_under": mult.get("lower") if mult.get("lower") == mult.get("lower") else None,
                     "game": game.get("title") or game.get("abbreviated_title") or ""})
    if skipped:
        print(f"(skipped {skipped} college lines — couldn't tell the school)")
    try:
        archive_board(rows, when)
    except Exception:  # noqa: BLE001
        pass
    return rows


# ----- your own line history: every board load is saved, so real-line backtests grow daily

def _board_path(date):
    d = os.path.join(data_dir(), "board")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{pd.Timestamp(date).date()}.csv")


def board_history(date):
    path = _board_path(date)
    if not os.path.exists(path):
        return pd.DataFrame(columns=["ts", "sport", "player", "stat", "line", "mult_over", "mult_under", "game"])
    return pd.read_csv(path, dtype={"player": str, "stat": str})


def archive_board(rows, date):
    """Save every Underdog line (only rows that changed since the last save that day)."""
    if not rows:
        return 0
    with _LOCK:
        old = board_history(date)
        last = {}
        for r in old.itertuples(index=False):
            last[(r.sport, r.player, r.stat)] = (r.line, r.mult_over, r.mult_under)
        ts = pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M")
        new = []
        for r in rows:
            k = (r["sport"], r["player"], r["stat"])
            v = (r["line"], r.get("mult_over"), r.get("mult_under"))
            if last.get(k) != v:
                new.append({"ts": ts, "sport": r["sport"], "player": r["player"], "stat": r["stat"],
                            "line": r["line"], "mult_over": r.get("mult_over"), "mult_under": r.get("mult_under"),
                            "game": r.get("game", "")})
        if new:
            pd.DataFrame(new).to_csv(_board_path(date), mode="a", index=False,
                                     header=not os.path.exists(_board_path(date)))
            _mark_dirty()
        return len(new)


def closing_prop_line(sport, player, stat, date):
    """The last line you saw on Underdog for this prop that day (your 'closing line')."""
    h = board_history(date)
    if h.empty:
        return np.nan
    h = h[(h["sport"] == sport) & (h["stat"] == stat) & _name_match(h["player"], player)]
    return float(h["line"].iloc[-1]) if len(h) else np.nan


def _supporting(reasons, side, k=3):
    return [t for tag, t in reasons if tag == side][:k]


STRICTNESS = {   # prop bar, game-pick min chance, how far off the market a game line must be
    "Strict": {"prop": 0.60, "team": 0.55, "edge": 1.25, "ml": 0.04},
    "Normal": {"prop": None, "team": 0.54, "edge": 1.00, "ml": 0.03},   # None = 2-pick break-even (57.7%)
    "Loose":  {"prop": 0.55, "team": 0.53, "edge": 0.75, "ml": 0.025},
}
STAT_PRIORITY = ["PTS", "REB", "AST", "PRA", "PASS_YDS", "REC_YDS", "RUSH_YDS", "RUSH_REC_YDS", "REC",
                 "3PM", "PR", "PA", "RA", "PASS_TD", "PASS_ATT", "COMP", "RUSH_ATT", "TARGETS"]


PROP_SORTS = {
    "Chance (highest first)": lambda r: (-r["prob"], -r.get("mult", 1)),
    "Value (chance × payout boost)": lambda r: (-r["prob"] * r.get("mult", 1), -r["prob"]),
    "Most reasons agreeing": lambda r: (-(r["agree"] - r["against"]), -r["prob"]),
    "Sport, then chance": lambda r: (r["sport"], -r["prob"]),
}


def sort_props(props, how="Chance (highest first)"):
    return sorted(props, key=PROP_SORTS.get(how, PROP_SORTS["Chance (highest first)"]))


def best_bets(sports=("NBA",), date=None, props_text="", use_board=True, max_props=40,
              min_team_prob=None, deep=True, log=True, strictness="Normal", progress=None, odds_budget=None):
    """Recommendations for a date: game picks + player props, with the reasons for each,
    close calls that just missed, a summary of everything scanned, and a suggested
    Underdog entry. Recommendations are saved as 'model' picks for the tracker."""
    fresh_memory()
    when = _day(date)
    if when >= _day():      # remember today's injury report for later replays of this day
        threading.Thread(target=snapshot_injuries, args=(list(sports), when), daemon=True).start()
    lvl = STRICTNESS.get(strictness, STRICTNESS["Normal"])
    prop_bar = lvl["prop"] or BREAK_EVEN["2-pick power"]
    min_team_prob = lvl["team"] if min_team_prob is None else min_team_prob
    sports = [s_.upper() for s_ in sports]
    scan = {"date": str(when.date()), "strictness": strictness, "prop_bar": prop_bar, "sports": {},
            "board": "not used", "board_lines": 0, "props_available": 0, "props_checked": 0,
            "is_future": when > _day()}
    print(f"=============== BEST BETS — {when.date()} ({strictness}) ===============")
    team_recs, team_near = [], []
    n_sp = max(1, len(sports))
    for si, sport in enumerate(sports):
        _PROGRESS.update(fn=progress, lo=si / n_sp * 0.35, hi=(si + 0.6) / n_sp * 0.35)
        info = {"games": 0, "no_lines": 0, "note": ""}
        scan["sports"][sport] = info
        try:
            games = [g for g in (_parse_event(e) for e in espn_scoreboard(sport, when)) if g and not g["completed"]]
            games = apply_book_lines(sport, games)
            info["games"] = len(games)
            if not games:
                info["note"] = "no games that day"
                print(f"({sport}: no games)")
                continue
            results = season_results(sport, when)
            R = fit_ratings(sport, results, when)
        except Exception as err:  # noqa: BLE001
            info["note"] = f"skipped: {str(err)[:60]}"
            print(f"({sport} game picks skipped: {err})")
            continue
        _PROGRESS.update(lo=(si + 0.6) / n_sp * 0.35, hi=(si + 1) / n_sp * 0.35)
        prefetch_teams(sport, games, when)
        for gi, g in enumerate(games):
            _report(gi / len(games), f"{sport}: analyzing game {gi + 1} of {len(games)} "
                                     f"({_short(g['away'])} @ {_short(g['home'])})")
            if np.isnan(g["home_spread"]) and np.isnan(g["total_line"]):
                info["no_lines"] += 1
            try:
                ga = game_analysis(sport, g, results, R, deep=deep and sport in ("NBA", "NFL"))
            except Exception as err:  # noqa: BLE001
                print(f"({sport} {_short(g['away'])} @ {_short(g['home'])} skipped: {err})")
                continue
            passed = []
            for b in ga["bets"]:
                need_gap = lvl["ml"] if b["market"] == "ML" else EDGE_TO_FLAG[sport] * lvl["edge"]
                ok = (b["gap"] >= need_gap
                      and b["prob"] >= (0.40 if b["market"] == "ML" else min_team_prob))
                rec = market_record(sport, b["market"])
                if rec and rec[0] is not None:
                    b["bt"] = (f"this kind of pick went {rec[0]:.0%} over {rec[1]} picks in the season replay"
                               + (f" (return {rec[2]:+.1%})" if rec[2] is not None else ""))
                off_why = market_off(sport, b["market"])
                off_why = (f"{off_why} in the season replay — switched off for now" if off_why
                           else live_market_off(sport, b["market"]))
                if ok and off_why:
                    team_near.append({"sport": sport, "ga": ga, "bet": b, "why_not": off_why})
                    continue
                if ok:
                    passed.append(b)
                    team_recs.append({"sport": sport, "ga": ga, "bet": b})
            if not passed and ga["bets"]:
                b = max((x for x in ga["bets"] if x["market"] != "ML"), key=lambda x: x["prob"], default=None)
                if b:
                    why_not = (f"model only {b['gap']:.1f} pts off the market (needs {EDGE_TO_FLAG[sport] * lvl['edge']:.1f})"
                               if b["gap"] < EDGE_TO_FLAG[sport] * lvl["edge"] else f"{b['prob']:.0%} — needs {min_team_prob:.0%}")
                    team_near.append({"sport": sport, "ga": ga, "bet": b, "why_not": why_not})

    _PROGRESS.update(fn=None)
    if progress:
        try:
            progress(0.35, "Loading props…")
        except Exception:  # noqa: BLE001
            pass
    # props: Underdog board and/or pasted lines
    cands, notes = [], []
    if use_board:
        try:
            board = underdog_board(sports, when)
            scan["board"], scan["board_lines"] = "loaded", len(board)
            cands += [dict(c, game_date=str(when.date())) for c in board]
            print(f"(Underdog board: {len(board)} lines for {', '.join(sports)} on {when.date()})")
        except RuntimeError as err:
            scan["board"] = "blocked"
            notes.append(str(err))
    pasted, _bad = parse_slate(props_text)
    for p_ in pasted:
        p_.setdefault("game_date", str(when.date()))
        cands.append(p_)
    # main stats first (best data), then by player so a team's games load once
    pri = {st: i_ for i_, st in enumerate(STAT_PRIORITY)}
    cands.sort(key=lambda c: (0 if c in pasted else 1, pri.get(c["stat"], 99), c["player"]))
    uniq, seen = [], set()
    for c in cands:
        key = (c["player"], c["stat"])
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    scan["props_available"] = len(uniq)
    prop_recs, prop_near, skipped = [], [], []
    todo = uniq if not max_props else uniq[:max_props]
    scan["props_todo"] = len(todo)          # how many it looked at (Quick slips checks this before reusing a scan)

    def run_fresh(c):
        return analyze(c["sport"], c["player"], c["stat"], float(c["line"]), team=c.get("team") or None,
                       game_date=c.get("game_date"), opponent=c.get("opponent"),
                       show_backtest=False, quiet=True)

    inj_sig = {}

    def injury_signature(sport_):
        if sport_ not in inj_sig:
            try:
                t_ = espn_injuries(sport_)
                inj_sig[sport_] = hashlib.md5(
                    t_[["player", "status"]].astype(str).to_csv(index=False).encode()).hexdigest()
            except Exception:  # noqa: BLE001
                inj_sig[sport_] = str(time.time())       # unknown → never reuse
        return inj_sig[sport_]

    def run_one(c):
        """Reuse a prop worked out in the last 45 minutes (e.g. by the 3 PM auto-scan) when
        nothing on that sport's injury report has changed since — same numbers, instant."""
        key = (c["sport"], _norm_name(c["player"]), c["stat"], float(c["line"]), str(c.get("game_date") or ""),
               str(_day().date()), round(CALIBRATION, 4), injury_signature(c["sport"]))
        hit = _RECENT.get(key)
        if hit and time.time() - hit[0] < RECENT_MINUTES * 60:
            return dict(hit[1])
        r_ = run_fresh(c)
        _RECENT[key] = (time.time(), r_)
        if len(_RECENT) > 5000:
            for k_ in sorted(_RECENT, key=lambda k__: _RECENT[k__][0])[:1000]:
                _RECENT.pop(k_, None)
        return r_
    # analyze several props at once; results keep their order
    from concurrent.futures import ThreadPoolExecutor
    outcomes = [None] * len(todo)
    done_n = [0]

    net0 = NET["fetches"]
    t_start = time.time()

    def tell():
        if not progress:
            return
        got = NET["fetches"] - net0
        mins = (time.time() - t_start) / 60
        msg = f"Checking props {done_n[0]} of {len(todo)}"
        if got:
            msg += f" · {got:,} games/files downloaded"
        if done_n[0] == 0 and mins > 1:
            msg += " · first props wait for their teams' games to download"
        try:
            progress(0.35 + 0.65 * done_n[0] / max(1, len(todo)), msg)
        except Exception:  # noqa: BLE001
            pass

    def wrapped(ix):
        try:
            outcomes[ix] = run_one(todo[ix])
        except Exception as err:  # noqa: BLE001
            outcomes[ix] = err
        with _LOCK:
            done_n[0] += 1
            tell()
    if todo:
        print(f"(checking {len(todo)} props, {PROP_WORKERS} at a time — first run of the day downloads each team's games)")
    stop_tick = threading.Event()

    def ticker():   # keeps the bar moving while downloads run, so it never looks frozen
        while not stop_tick.wait(3):
            with _LOCK:
                tell()
    tick = threading.Thread(target=ticker, daemon=True)
    tick.start()
    try:
        with ThreadPoolExecutor(max_workers=PROP_WORKERS) as ex:
            list(ex.map(wrapped, range(len(todo))))
    finally:
        stop_tick.set()
        threading.Thread(target=save_cache, daemon=True).start()

    # ---- sportsbook odds for the strongest candidates (spends Odds API credits, strongest first)
    if odds_key() and todo:
        if progress:
            try:
                progress(0.99, "Checking sportsbook odds on the best candidates…")
            except Exception:  # noqa: BLE001
                pass
        budget = int(get_settings().get("odds_credits_per_run") or ODDS_CREDITS_PER_RUN) \
            if odds_budget is None else int(odds_budget)
        rich = _MKT["credits_left"] is not None and _MKT["credits_left"] >= PAID_PLAN_CREDITS
        if rich and odds_budget is None:
            budget = max(budget, PAID_BUDGET_PER_RUN)      # a paid plan: check nearly everything
        if _MKT["credits_left"] is not None:            # keep a small reserve for game lines
            budget = max(0, min(budget, _MKT["credits_left"] - ODDS_RESERVE))
        if _MKT.get("out"):
            budget = 0
        strong = sorted((ix for ix, r in enumerate(outcomes) if isinstance(r, dict) and not r.get("skip")
                         and r["prob"] >= (0.52 if rich else 0.55) and not (r.get("market") or {}).get("n_books")
                         and r["stat"] in ODDS_MARKET.get(r["sport"], {})),
                        key=lambda ix: -outcomes[ix]["prob"])
        groups = {}
        for ix in strong:
            r = outcomes[ix]
            groups.setdefault((r["sport"], r.get("team_name"), r["game_date"]), []).append(r["stat"])
        # split the budget across games strongest-first, then buy them all at once (was one game at a time)
        plan, left_b = [], budget
        for (sp, tn, gd), stats_ in groups.items():
            st_u = list(dict.fromkeys(stats_))
            if left_b <= 0:
                break
            give = min(len(st_u), left_b)
            plan.append((sp, tn, gd, st_u, give))
            left_b -= give
        spent = 0

        def buy(job):
            sp, tn, gd, st_u, give = job
            try:
                return fetch_book_props(sp, tn, gd, st_u, budget=give)
            except Exception as err:  # noqa: BLE001
                _MKT["errors"].append(str(err)[:80])
                return 0
        if plan:
            with ThreadPoolExecutor(max_workers=min(8, len(plan))) as ex:
                spent = sum(ex.map(buy, plan))
        if spent:
            redo = []
            for ix, r in enumerate(outcomes):   # re-run every prop the new odds cover (fast — all cached)
                if not isinstance(r, dict) or (r.get("market") or {}).get("n_books"):
                    continue
                mv = market_view(r["sport"], r["player"], r["stat"], r["line"], r["spread"], r.get("team_name"))
                if mv and mv["n_books"]:
                    redo.append(ix)

            def rerun(ix):
                try:
                    outcomes[ix] = run_fresh(todo[ix])
                except Exception:  # noqa: BLE001
                    pass
            if redo:
                with ThreadPoolExecutor(max_workers=PROP_WORKERS) as ex:
                    list(ex.map(rerun, redo))
        left = _MKT["credits_left"]
        scan["odds_credits"] = spent
        if _MKT.get("out"):
            notes.append(f"Sportsbook odds: {_MKT['out']}. Props were judged on the model (and PrizePicks) only.")
        elif budget == 0 and left is not None:
            notes.append(f"Sportsbook odds: only {left} credits left — saving them for game lines, so props "
                         "were judged on the model (and PrizePicks) only.")
        else:
            notes.append(f"Sportsbook odds: used {spent} credit(s) this run"
                         + (f", {left} left this month." if left is not None else ".")
                         + ("" if spent else " (nothing strong enough to check, or already checked today.)"))
        scan["credits_left"] = left
    for c, r in zip(todo, outcomes):
        scan["props_checked"] += 1
        if isinstance(r, Exception) or r is None:
            skipped.append(f"{c['player']} {c['stat']}: {str(r)[:70]}")
            continue
        mult = c.get(f"mult_{r['pick'].lower()}", 1) if "mult_over" in c else 1
        if mult is None:
            skipped.append(f"{r['player']} {r['stat']}: Underdog doesn't offer the {r['pick'].lower()}")
            continue
        r["mult"] = float(mult or 1)
        r["eff_prob"] = r["prob"] * r["mult"]   # a 0.85x leg has to hit more often to be worth it
        if r.get("skip"):
            skipped.append(f"{r['player']}: " + (r.get("skip_why") or (f"listed {r['status']}" if r["status"] else
                           f"hasn't played his team's last {r['missed']} games")))
            continue
        if r["eff_prob"] >= prop_bar and r["agree"] >= r["against"] and not r.get("clash") \
                and not r.get("cat_off") and not r.get("line_jump"):
            prop_recs.append(r)
        elif r["prob"] >= 0.52:
            r["why_not"] = (f"{r['prob']:.0%} but pays ×{r['mult']:.2f} — counts as {r['eff_prob']:.0%}, needs {prop_bar:.1%}"
                            if r["prob"] >= prop_bar > r["eff_prob"]
                            else f"{r['prob']:.0%} — needs {prop_bar:.1%}" if r["prob"] < prop_bar
                            else "model and sportsbooks disagree sharply" if r.get("clash")
                            else f"{r['cat_off']} — switched off for now" if r.get("cat_off")
                            else "line jumped way above his recent numbers — books likely know about a bigger role"
                            if r.get("line_jump")
                            else f"reasons split {r['agree']} for / {r['against']} against")
            prop_near.append(r)
    if max_props and len(uniq) > max_props:
        notes.append(f"Checked {max_props} of {len(uniq)} props — raise 'Max props to check' or tick "
                     "'Check every prop' to scan them all.")
    prop_recs = sort_props(prop_recs)
    try:
        checked_ok = [r for r in outcomes if isinstance(r, dict) and not r.get("skip")]
        log_shadow(checked_ok, {(r["player"], r["stat"]) for r in prop_recs})
    except Exception:  # noqa: BLE001
        pass
    prop_near.sort(key=lambda r: r["prob"], reverse=True)
    team_recs.sort(key=lambda x: x["bet"]["prob"], reverse=True)
    team_near.sort(key=lambda x: x["bet"]["prob"], reverse=True)

    # ---- why the list might be short
    tips = []
    if scan["board"] == "loaded" and scan["board_lines"] == 0:
        tips.append("Underdog had no lines up for that date yet — they usually post most lines the morning "
                    "of the game. Run it again then, or paste lines.")
    if scan["board"] == "blocked" and not pasted:
        tips.append("Underdog's board couldn't be loaded, so no props were checked — paste the lines you're "
                    "looking at into the box.")
    for sp, info in scan["sports"].items():
        if info["games"] and info["no_lines"]:
            tips.append(f"{sp}: {info['no_lines']} of {info['games']} games have no betting lines posted yet — "
                        "those can't produce game picks until they do.")
    if (prop_near or team_near) and strictness != "Loose":
        tips.append(f"{len(prop_near) + len(team_near)} picks just missed. 'Loose' shows more (smaller edges).")
    scan["tips"] = tips

    print("\nScanned: " + "; ".join(f"{sp} {i_['games']} games" + (f" ({i_['no_lines']} without lines)" if i_["no_lines"] else "")
                                  for sp, i_ in scan["sports"].items())
          + f"; props checked {scan['props_checked']} of {scan['props_available']} (board: {scan['board']})")
    print(f"\nPLAYER PROPS  ({len(prop_recs)} clear the {prop_bar:.1%} bar)")
    if not prop_recs:
        print("  None. Passing is a fine result.")
    for i_, r in enumerate(prop_recs, 1):
        m_ = f"  ×{r['mult']:.2f} payout" if abs(r["mult"] - 1) > 0.001 else ""
        print(f"  {i_}. [{r['sport']}] {r['player']} {r['pick']} {r['line']} {r['stat']} — {r['prob']:.0%}"
              f"  (proj {r['projection']:.1f}, {r['agree']} reasons for / {r['against']} against){m_}")
        for t in _supporting(r["reasons"], r["pick"]):
            print(f"       ▸ {t}")
    print(f"\nGAME PICKS  ({len(team_recs)})")
    if not team_recs:
        print("  None clear the bar.")
    for i_, x in enumerate(team_recs, 1):
        ga, b = x["ga"], x["bet"]
        print(f"  {i_}. [{x['sport']}] {ga['away']} @ {ga['home']}: {b['label']} ({b['market']}) — {b['prob']:.0%}"
              f"  · {b['why']}")
        for t in _supporting(ga["reasons"], b["pick"]):
            print(f"       ▸ {t}")
    if prop_near or team_near:
        print("\nCLOSE CALLS (didn't make it):")
        for r in prop_near[:8]:
            print(f"  [{r['sport']}] {r['player']} {r['pick']} {r['line']} {r['stat']} — {r['why_not']}")
        for x in team_near[:6]:
            print(f"  [{x['sport']}] {x['ga']['away']} @ {x['ga']['home']}: {x['bet']['label']} — {x['why_not']}")
    if len(prop_recs) >= 2:
        live = [r for r in prop_recs if not _started(r.get("game_start"))]   # no legs from games under way
        if len(live) >= 2:
            best_entries(live[:12], show=3)
    if tips:
        print("\nWhy the list might be short:\n  " + "\n  ".join(tips))
    if notes or skipped:
        print("\nNotes:\n  " + "\n  ".join((notes + skipped)[:12]))
    print("\nThese are model leans, not sure things. Check injury news right before you bet.")
    if log:
        for r in prop_recs:
            log_pick(r, source="model")
        for x in team_recs:
            log_team_bet(x["sport"], x["ga"], x["bet"], source="model")
    checked = [r for r in outcomes if isinstance(r, dict) and not r.get("skip")]
    try:
        stacks = find_stacks(checked)
    except Exception:  # noqa: BLE001
        stacks = []
    try:
        middles = find_middles(checked)[:6]
    except Exception:  # noqa: BLE001
        middles = []
    for st_ in stacks[:3]:
        print(f"🔗 Stack: {st_['a']['player']} {st_['a']['pick']} {st_['a']['line']:g} {st_['a']['stat']} + "
              f"{st_['b']['player']} {st_['b']['pick']} {st_['b']['line']:g} {st_['b']['stat']} — both hit "
              f"{st_['both']:.0%} ({st_['lift'] * 100:+.1f} pts vs. if unrelated)")
    for md in middles[:3]:
        r_ = md["r"]
        print(f"🎯 Middle: {r_['player']} {r_['stat']} OVER {md['lo']:g} ({md['over_site']}) + UNDER {md['hi']:g} "
              f"({md['under_site']}) — both win {md['p_mid']:.0%}")
    _LAST["best"] = {"props": prop_recs, "team": team_recs, "near_props": prop_near, "near_team": team_near,
                     "scan": scan, "skipped": skipped, "notes": notes, "stacks": stacks, "middles": middles}
    return _LAST["best"]


# ====================================================================== TENNIS =====
# Who wins a tennis match (ATP + WTA), plus total games / set score from the same model.
# Everything below runs on free data:
#   * tennis-data.co.uk — every tour-level result since 2000 with surface, indoor/outdoor, round,
#     best-of, set scores, retirements and closing odds (Pinnacle + market average). Updated weekly.
#   * ESPN tennis scoreboard — today's matches, the last few days' results (incl. qualifying),
#     players' countries and the venue.
#   * The Odds API (your key) — match winner / game spread / total games from US + EU books, for the
#     Slams and the 1000/500 events it carries.
#   * Kalshi — free public match-winner markets for most ATP/WTA matches (no key).
import math as _m

TEN_TOURS = ("ATP", "WTA")
TEN_SURFACES = ("Hard", "Clay", "Grass")

# venue → (country, altitude in metres). Altitude makes the ball fly: more aces/holds, shorter points.
TEN_VENUES = {
    "'s-Hertogenbosch": ("Netherlands", 0), "Abu Dhabi": ("United Arab Emirates", 0), "Acapulco": ("Mexico", 0),
    "Adelaide": ("Australia", 50), "Almaty": ("Kazakhstan", 800), "Antalya": ("Turkey", 0), "Antwerp": ("Belgium", 0),
    "Astana": ("Kazakhstan", 347), "Atlanta": ("United States", 320), "Auckland": ("New Zealand", 0),
    "Austin": ("United States", 150), "Bad Homburg": ("Germany", 190), "Banja Luka": ("Bosnia", 160),
    "Barcelona": ("Spain", 50), "Basel": ("Switzerland", 260), "Bastad": ("Sweden", 0), "Beijing": ("China", 50),
    "Belgrade": ("Serbia", 120), "Berlin": ("Germany", 35), "Birmingham": ("United Kingdom", 140),
    "Bogota": ("Colombia", 2640), "Brisbane": ("Australia", 30), "Bucharest": ("Romania", 70),
    "Budapest": ("Hungary", 100), "Buenos Aires": ("Argentina", 25), "Cagliari": ("Italy", 0),
    "Cancun": ("Mexico", 0), "Charleston": ("United States", 0), "Chengdu": ("China", 500),
    "Chennai": ("India", 0), "Chicago": ("United States", 180), "Cincinnati": ("United States", 250),
    "Cleveland": ("United States", 200), "Cluj-Napoca": ("Romania", 360), "Cordoba": ("Argentina", 390),
    "Courmayeur": ("Italy", 1224), "Dallas": ("United States", 130), "Delray Beach": ("United States", 0),
    "Doha": ("Qatar", 0), "Dubai": ("United Arab Emirates", 0), "Eastbourne": ("United Kingdom", 0),
    "Estoril": ("Portugal", 0), "Florence": ("Italy", 50), "Fort Worth": ("United States", 200),
    "Gdynia": ("Poland", 0), "Geneva": ("Switzerland", 375), "Gijon": ("Spain", 0), "Granby": ("Canada", 100),
    "Gstaad": ("Switzerland", 1050), "Guadalajara": ("Mexico", 1566), "Guangzhou": ("China", 20),
    "Halle": ("Germany", 100), "Hamburg": ("Germany", 10), "Hangzhou": ("China", 10), "Hobart": ("Australia", 0),
    "Hong Kong": ("Hong Kong", 0), "Houston": ("United States", 15), "Hua Hin": ("Thailand", 0),
    "Indian Wells": ("United States", 40), "Istanbul": ("Turkey", 40), "Jiujiang": ("China", 30),
    "Kitzbuhel": ("Austria", 760), "Lausanne": ("Switzerland", 400), "Linz": ("Austria", 270),
    "London": ("United Kingdom", 20), "Los Cabos": ("Mexico", 0), "Luxembourg": ("Luxembourg", 300),
    "Lyon": ("France", 170), "Madrid": ("Spain", 657), "Mallorca": ("Spain", 0), "Marbella": ("Spain", 0),
    "Marrakech": ("Morocco", 470), "Marseille": ("France", 0), "Melbourne": ("Australia", 30),
    "Merida": ("Mexico", 10), "Metz": ("France", 180), "Miami": ("United States", 0), "Monastir": ("Tunisia", 0),
    "Monte Carlo": ("Monaco", 0), "Monterrey": ("Mexico", 540), "Montpellier": ("France", 30),
    "Montreal": ("Canada", 40), "Moscow": ("Russia", 150), "Munich": ("Germany", 520), "Nanchang": ("China", 30),
    "Napoli": ("Italy", 0), "New York": ("United States", 10), "Newport": ("United States", 0),
    "Ningbo": ("China", 0), "Nottingham": ("United Kingdom", 50), "Nur-Sultan": ("Kazakhstan", 347),
    "Osaka": ("Japan", 0), "Ostrava": ("Czech Republic", 220), "Palermo": ("Italy", 0), "Paris": ("France", 35),
    "Parma": ("Italy", 50), "Portoroz": ("Slovenia", 0), "Prague": ("Czech Republic", 200), "Pune": ("India", 560),
    "Queens Club": ("United Kingdom", 10), "Quito": ("Ecuador", 2850), "Rabat": ("Morocco", 50),
    "Rio de Janeiro": ("Brazil", 0), "Riyadh": ("Saudi Arabia", 610), "Rome": ("Italy", 20),
    "Rosmalen": ("Netherlands", 0), "Rotterdam": ("Netherlands", 0), "San Diego": ("United States", 0),
    "San Jose": ("United States", 25), "Santiago": ("Chile", 570), "Sao Paulo": ("Brazil", 760),
    "Seoul": ("South Korea", 40), "Shanghai": ("China", 5), "Shenzhen": ("China", 0), "Singapore": ("Singapore", 0),
    "Sofia": ("Bulgaria", 550), "St. Petersburg": ("Russia", 0), "Stockholm": ("Sweden", 0),
    "Strasbourg": ("France", 140), "Stuttgart": ("Germany", 250), "Sydney": ("Australia", 0),
    "Tallinn": ("Estonia", 0), "Tel Aviv": ("Israel", 0), "Tenerife": ("Spain", 0), "Tokyo": ("Japan", 40),
    "Toronto": ("Canada", 80), "Turin": ("Italy", 240), "Umag": ("Croatia", 0), "Vienna": ("Austria", 190),
    "Warsaw": ("Poland", 100), "Washington": ("United States", 20), "Winston-Salem": ("United States", 280),
    "Wuhan": ("China", 30), "Zhengzhou": ("China", 100), "Zhuhai": ("China", 0), "Mexico City": ("Mexico", 2240),
    "Guayaquil": ("Ecuador", 0), "Lima": ("Peru", 150), "Montevideo": ("Uruguay", 40), "Kyiv": ("Ukraine", 170),
    "Athens": ("Greece", 70), "Hertogenbosch": ("Netherlands", 0), "Bad Gastein": ("Austria", 1000),
    "Iasi": ("Romania", 60), "Rouen": ("France", 30), "Prostejov": ("Czech Republic", 225),
}

_REGION = {
    "Europe": "United Kingdom Netherlands Belgium Germany Spain Switzerland Sweden Serbia Romania Hungary Italy "
              "Croatia Austria Luxembourg France Monaco Russia Czech Republic Slovenia Poland Bulgaria Estonia "
              "Portugal Bosnia Turkey Ukraine Greece Norway Denmark Finland Ireland Slovakia Latvia Lithuania "
              "Georgia Belarus Moldova Montenegro North Macedonia Albania Cyprus Iceland Israel Kazakhstan Armenia",
    "NAmerica": "United States USA Canada Mexico Puerto Rico",
    "SAmerica": "Argentina Brazil Chile Colombia Ecuador Peru Uruguay Paraguay Bolivia Venezuela",
    "Asia": "China Japan South Korea Korea India Thailand Singapore Hong Kong Chinese Taipei Taiwan Indonesia "
            "Malaysia Philippines Vietnam Uzbekistan",
    "Oceania": "Australia New Zealand",
    "MidEast": "United Arab Emirates Qatar Saudi Arabia Bahrain Egypt Tunisia Morocco South Africa Oman Kuwait Jordan",
}
_COUNTRY_REGION = {}
for _r, _cs in _REGION.items():
    for _c in _cs.replace("United Kingdom", "United_Kingdom").replace("United States", "United_States").replace(
            "United Arab Emirates", "United_Arab_Emirates").replace("Czech Republic", "Czech_Republic").replace(
            "South Korea", "South_Korea").replace("Hong Kong", "Hong_Kong").replace("New Zealand", "New_Zealand").replace(
            "Puerto Rico", "Puerto_Rico").replace("Saudi Arabia", "Saudi_Arabia").replace("South Africa", "South_Africa").replace(
            "Chinese Taipei", "Chinese_Taipei").replace("North Macedonia", "North_Macedonia").split():
        _COUNTRY_REGION[_c.replace("_", " ").lower()] = _r
_COUNTRY_ALIAS = {"great britain": "united kingdom", "gbr": "united kingdom", "england": "united kingdom",
                  "usa": "united states", "czechia": "czech republic", "korea, republic of": "south korea",
                  "republic of korea": "south korea", "türkiye": "turkey", "turkiye": "turkey",
                  "bosnia and herzegovina": "bosnia", "uae": "united arab emirates"}


def ten_country(c):
    c = str(c or "").strip().lower()
    return _COUNTRY_ALIAS.get(c, c)


def ten_region(country):
    return _COUNTRY_REGION.get(ten_country(country), "")


# Calendar: the 4 Slams start roughly on these dates (month, day). The week or two BEFORE one,
# top players often treat small events as warm-ups (and pull out or coast) — measured below.
TEN_SLAM_STARTS = ((1, 12), (5, 24), (6, 29), (8, 30))


def ten_pre_slam(d):
    d = pd.Timestamp(d)
    for mo, dy in TEN_SLAM_STARTS:
        s = pd.Timestamp(year=d.year, month=mo, day=dy)
        if 0 < (s - d).days <= 13:
            return 1.0
    return 0.0


TEN_LOW_LEVELS = {"ATP250", "WTA250", "WTA125", "International", "WTA251", "Challenger"}
TEN_BIG_LEVELS = {"Grand Slam", "Masters 1000", "Masters Cup", "WTA1000", "Tour Championships", "Masters"}
TEN_ROUND_ORDER = {"1st Round": 1, "2nd Round": 2, "3rd Round": 3, "4th Round": 4, "Quarterfinals": 5,
                   "Semifinals": 6, "The Final": 7, "Round Robin": 3}


def ten_level_group(level):
    lv = str(level or "")
    if lv in TEN_BIG_LEVELS or "1000" in lv or "Slam" in lv:
        return "big"
    if lv in TEN_LOW_LEVELS or "250" in lv or "125" in lv:
        return "low"
    return "mid"


# --------------------------------------------------------------- the rating engine
class TennisModel:
    """Elo per player (overall + per surface + indoor) with everything a match leaves behind:
    games played lately (fatigue), last match date (rust), retirements (injury), recent form vs
    expectation, travel between continents, head-to-head, and how often his sets go to tiebreaks
    (serve dominance → total games)."""

    def __init__(self, P=None):
        self.P = dict(TEN_PARAMS) | (P or {})
        self.pl = {}
        self.h2h = {}
        self.n_matches = 0
        self.last_date = None
        self.sv = {}          # serve/return memory per player (from the match-stats files)
        self.svbase = {}      # (surface) -> [aces, double faults, serve points] for the tour
        self.court = {}       # tournament -> (aces hit, aces expected from the players) = court speed

    def _sv(self, name):
        s = self.sv.get(name)
        if s is None:
            s = {"spw": 0.0, "rpw": 0.0, "w": 0.0, "ace": 1.0, "df": 1.0, "aa": 1.0, "n": 0, "na": 0,
                 "mins": [], "hand": "", "ht": np.nan, "born": np.nan, "ioc": "", "last": None}
            self.sv[name] = s
        return s

    def sv_base(self, surface):
        a, d, n = self.svbase.get(surface, (0, 0, 0))
        dflt = TEN_PROPS.get(self.P.get("tour", "ATP"), TEN_PROPS["ATP"])["base"].get(surface, (0.07, 0.04))
        if n < 2000:
            return dflt
        return (a / n, d / n)

    def serve_update(self, r):
        """Record one match's serve stats (a row of the match-stats files)."""
        surf = r["surface"]
        for me, op, pre, opre in ((r["w"], r["l"], "w_", "l_"), (r["l"], r["w"], "l_", "w_")):
            s, o = self._sv(me), self._sv(op)
            hand, ht, age, ioc = r.get(pre + "hand"), r.get(pre + "ht"), r.get(pre + "age"), r.get(pre + "ioc")
            if isinstance(hand, str) and hand in "LR":
                s["hand"] = hand
            if ht == ht and ht:
                s["ht"] = float(ht)
            if age == age and age:
                s["born"] = r["date"].year + r["date"].dayofyear / 365.25 - float(age)
            if isinstance(ioc, str) and ioc:
                s["ioc"] = ioc
            mins = r.get("minutes")
            if mins == mins and mins:
                s["mins"] = [x for x in s["mins"] if (r["date"] - x[0]).days <= 14] + [(r["date"], float(mins))]
            s["last"] = r["date"]
        if r.get("ret"):
            return
        for me, op, pre, opre in ((r["w"], r["l"], "w_", "l_"), (r["l"], r["w"], "l_", "w_")):
            s, o = self._sv(me), self._sv(op)
            sv, osv = r.get(pre + "svpt"), r.get(opre + "svpt")
            if not (sv == sv and osv == osv and sv and osv and sv > 0 and osv > 0):
                continue
            won = r.get(pre + "1stWon", np.nan) + r.get(pre + "2ndWon", np.nan)
            owon = r.get(opre + "1stWon", np.nan) + r.get(opre + "2ndWon", np.nan)
            if won == won and owon == owon:
                a_ = 0.08
                spw, rpw = won / sv, 1 - owon / osv
                base_s = 0.64 if self.P.get("tour") != "WTA" else 0.565
                s["spw"] = (1 - a_) * s["spw"] + a_ * (spw - base_s)
                s["rpw"] = (1 - a_) * s["rpw"] + a_ * (rpw - (1 - base_s))
                s["w"] = min(s["w"] + 1, 60)
            ace, df = r.get(pre + "ace"), r.get(pre + "df")
            if ace == ace and df == df:
                b = self.sv_base(surf)
                a_ = 0.06
                ar, dr = ace / sv / max(b[0], 1e-3), df / sv / max(b[1], 1e-3)
                s["ace"] = (1 - a_) * s["ace"] + a_ * ar
                s["df"] = (1 - a_) * s["df"] + a_ * dr
                ck = r.get("loc")
                if ck:
                    c0 = self.court.get(ck, (0.0, 0.0))
                    self.court[ck] = (c0[0] + ace, c0[1] + sv * b[0] * s["ace"])
                o["aa"] = (1 - a_) * o["aa"] + a_ * ar
                s["n"] += 1
                o["na"] += 1
                x = self.svbase.get(surf, (0, 0, 0))
                self.svbase[surf] = (x[0] + ace, x[1] + df, x[2] + sv)

    def court_speed(self, loc):
        """Aces at this tournament vs what its players usually hit (1.0 = average; shrunk)."""
        a, e = self.court.get(_ten_city(loc) if loc else "", (0.0, 0.0))
        return float(np.clip((a + 100) / (e + 100), 0.3, 3.0))

    def serve_view(self, name):
        """What the serve stats say about one player (shrunk toward average when there are few matches)."""
        s = self.sv.get(name) or self._sv(name)
        k = 8.0
        dom = (s["spw"] + s["rpw"]) * s["w"] / (s["w"] + k)
        return {"dom": dom, "spw": s["spw"] * s["w"] / (s["w"] + k), "rpw": s["rpw"] * s["w"] / (s["w"] + k),
                "ace": (s["ace"] * s["n"] + 6) / (s["n"] + 6), "df": (s["df"] * s["n"] + 6) / (s["n"] + 6),
                "aa": (s["aa"] * s["na"] + 10) / (s["na"] + 10), "n": s["n"], "hand": s["hand"], "ht": s["ht"],
                "born": s["born"], "ioc": s["ioc"], "mins": s["mins"], "w": s["w"]}

    def _get(self, name):
        p = self.pl.get(name)
        if p is None:
            p = {"elo": 1500.0, "n": 0, "se": {}, "sn": {}, "ind": 0.0, "indn": 0, "last": None,
                 "recent": [], "form": 0.0, "ret": None, "region": "", "tb": 0, "sets": 0, "gps": 0.0,
                 "gw": 0, "gt": 0, "wins": 0, "lvl": {}, "first": None, "pts": np.nan, "rank": np.nan}
            self.pl[name] = p
        return p

    def known(self, name):
        p = self.pl.get(name)
        return p is not None and p["n"] > 0

    def _k(self, n):
        P = self.P
        return P["k_num"] / (n + P["k_off"]) ** P["k_exp"]

    def rating(self, name, surface):
        p = self._get(name)
        se = p["se"].get(surface, p["elo"])
        sn = p["sn"].get(surface, 0)
        w = self.P["surf_w"] * sn / (sn + self.P["surf_n"])
        return (1 - w) * p["elo"] + w * se

    def features(self, a, b, when, surface, indoor, bo, level, region, venue_alt=0.0, country="", ca="", cb=""):
        """Feature vector for A beating B (A's side) + a dict of human-readable parts."""
        P = self.P
        pa, pb = self._get(a), self._get(b)
        when = pd.Timestamp(when)
        ra, rb = self.rating(a, surface), self.rating(b, surface)
        x = (ra - rb) * _m.log(10) / 400
        bo5 = 1.0 if int(bo or 3) == 5 else 0.0
        lg = ten_level_group(level)

        def games_since(p, lo, hi):
            g = 0
            for d, gm, _st, _rg in p["recent"]:
                age = (when - d).days
                if lo <= age <= hi:
                    g += gm
            return g

        def rust(p):
            if p["last"] is None:
                return 0.0
            days = (when - p["last"]).days
            return float(np.clip((days - 21) / 60, 0, 2.0)) if days > 21 else 0.0

        def hurt(p):
            if p["ret"] is None:
                return 0.0
            days = (when - p["ret"]).days
            # retired / pulled out recently, and hasn't finished a match since
            if 0 <= days <= 60 and (p["last"] is None or p["last"] <= p["ret"]):
                return 1.0
            return 0.5 if 0 <= days <= 30 else 0.0

        def travel(p):
            if not region or not p["region"] or p["last"] is None:
                return 0.0
            days = (when - p["last"]).days
            return 1.0 if p["region"] != region and days <= 10 else 0.0

        def ind_skill(p):
            return p["ind"] * p["indn"] / (p["indn"] + P["ind_n"])

        h = self.h2h.get((a, b), (0.0, 0))
        h2h = h[0] / (h[1] + P["h2h_n"])
        f = {
            "x": x,
            "x_bo5": x * bo5,
            "x_low": x * (1.0 if lg == "low" else 0.0),
            "x_preslam": x * ten_pre_slam(when) * (0.0 if lg == "big" else 1.0),
            "x_minor": x * (1.0 if str(level) in ("Challenger", "ITF", "WTA125") else 0.0),
            "fat3": (games_since(pa, 0, 3) - games_since(pb, 0, 3)) / 10.0,
            "fat14": (games_since(pa, 4, 14) - games_since(pb, 4, 14)) / 30.0,
            "rust": rust(pa) - rust(pb),
            "hurt": hurt(pa) - hurt(pb),
            "form": pa["form"] - pb["form"],
            "indoor": (ind_skill(pa) - ind_skill(pb)) * (1.0 if indoor else -0.35),
            "travel": travel(pa) - travel(pb),
            "h2h": h2h,
            "new": (1.0 if pa["n"] < 10 else 0.0) - (1.0 if pb["n"] < 10 else 0.0),
            "pts": (_m.log(pa["pts"]) if pa["pts"] > 0 else P["pts_miss"]) - (_m.log(pb["pts"]) if pb["pts"] > 0 else P["pts_miss"]),
        }
        # serve / return strength and the rest of what the match-stats files know
        va, vb = self.serve_view(a), self.serve_view(b)
        f["dom"] = (va["dom"] - vb["dom"]) * 10
        f["lefty"] = 1.0 if (va["hand"] == "L" and vb["hand"] == "R") else -1.0 if (vb["hand"] == "L" and va["hand"] == "R") else 0.0
        f["height"] = (va["ht"] - vb["ht"]) / 10 if (va["ht"] == va["ht"] and vb["ht"] == vb["ht"]) else 0.0
        yr = when.year + when.dayofyear / 365.25
        age_a = yr - va["born"] if va["born"] == va["born"] else np.nan
        age_b = yr - vb["born"] if vb["born"] == vb["born"] else np.nan
        f["age30"] = (max(age_a - 30, 0) - max(age_b - 30, 0)) / 3 if (age_a == age_a and age_b == age_b) else 0.0
        f["mins3"] = (sum(m for d, m in va["mins"] if 0 <= (when - d).days <= 3)
                      - sum(m for d, m in vb["mins"] if 0 <= (when - d).days <= 3)) / 100
        cty = ten_country(country)
        home_a = bool(cty) and (ten_country(ca) == cty or TEN_IOC.get(va["ioc"], "") == cty)
        home_b = bool(cty) and (ten_country(cb) == cty or TEN_IOC.get(vb["ioc"], "") == cty)
        f["home"] = float(home_a) - float(home_b)
        info = {"ra": ra, "rb": rb, "na": pa["n"], "nb": pb["n"],
                "g3a": games_since(pa, 0, 3), "g3b": games_since(pb, 0, 3),
                "g14a": games_since(pa, 4, 14), "g14b": games_since(pb, 4, 14),
                "lasta": pa["last"], "lastb": pb["last"], "reta": pa["ret"], "retb": pb["ret"],
                "forma": pa["form"], "formb": pb["form"], "h2h_n": h[1], "h2h_sum": h[0],
                "rega": pa["region"], "regb": pb["region"], "inda": ind_skill(pa), "indb": ind_skill(pb),
                "tba": pa["tb"] / max(pa["sets"], 1), "tbb": pb["tb"] / max(pb["sets"], 1),
                "setsa": pa["sets"], "setsb": pb["sets"],
                "gwa": pa["gw"] / max(pa["gt"], 1), "gwb": pb["gw"] / max(pb["gt"], 1),
                "sva": va, "svb": vb, "agea": age_a, "ageb": age_b}
        return f, info

    def prob(self, f, coef=None):
        c = coef or self.P["coef"]
        z = sum(c.get(k, 0.0) * v for k, v in f.items())
        return 1 / (1 + _m.exp(-z)), z

    def set_rank(self, name, rank, pts):
        """Latest ranking points. A player the model hasn't seen yet starts from them instead of 1500."""
        p = self._get(name)
        try:
            pts = float(pts)
        except (TypeError, ValueError):
            pts = np.nan
        if not np.isnan(pts) and pts > 0:
            if p["n"] == 0:
                p["elo"] = self.P["init_a"] + self.P["init_b"] * _m.log(pts)
            p["pts"] = pts
        try:
            p["rank"] = float(rank)
        except (TypeError, ValueError):
            pass

    def update(self, w, l, when, surface, indoor, bo, level, region, sets, comment):
        """Record a finished match (w beat l)."""
        P = self.P
        when = pd.Timestamp(when)
        comment = str(comment or "")
        walkover = comment.lower().startswith(("walk", "w/o", "award", "cancel"))
        retired = comment.lower().startswith(("ret", "rrt", "def"))
        pw, pl = self._get(w), self._get(l)
        if walkover:
            pl["ret"] = when
            return
        ew = 1 / (1 + 10 ** ((pl["elo"] - pw["elo"]) / 400))
        sw, sl = self.rating(w, surface), self.rating(l, surface)
        esw = 1 / (1 + 10 ** ((sl - sw) / 400))
        gw = sum(a for a, _ in sets)
        gl = sum(b for _, b in sets)
        mult = 0.5 if retired else 1.0
        if P.get("mov") and gw + gl > 0 and not retired:
            share = gw / (gw + gl)
            mult *= float(np.clip(1 + P["mov"] * (share - 0.55) / 0.1, 0.6, 1.6))
        # residual vs expectation (form), measured before updating
        for p, e, won in ((pw, esw, 1.0), (pl, 1 - esw, 0.0)):
            p["form"] = P["form_decay"] * p["form"] + (1 - P["form_decay"]) * (won - e)
        kw, kl = self._k(pw["n"]) * mult, self._k(pl["n"]) * mult
        pw["elo"] += kw * (1 - ew)
        pl["elo"] -= kl * (1 - ew)
        for p, sgn, e in ((pw, 1, esw), (pl, -1, 1 - esw)):
            if surface not in p["se"]:
                p["se"][surface] = p["elo"] - sgn * self._k(p["n"]) * mult * (1 - e)
                p["sn"][surface] = 0
            ks = self._k(p["sn"][surface]) * mult * P["surf_k"]
            p["se"][surface] += ks * (1 - e) if sgn > 0 else -ks * e
            p["sn"][surface] += 1
            p["n"] += 1
            if indoor:
                p["ind"] = (p["ind"] * p["indn"] + ((1.0 if sgn > 0 else 0.0) - e)) / (p["indn"] + 1)
                p["indn"] += 1
        # fatigue + tiebreak tendency
        n_sets = len(sets)
        tbs = sum(1 for a, b in sets if {a, b} == {7, 6})
        for p, mine, theirs in ((pw, gw, gl), (pl, gl, gw)):
            p["recent"] = [r for r in p["recent"] if (when - r[0]).days <= 21] + [(when, gw + gl, n_sets, region)]
            p["last"] = when
            p["region"] = region or p["region"]
            if not retired and n_sets:
                p["tb"] += tbs
                p["sets"] += n_sets
                p["gw"] += mine
                p["gt"] += mine + theirs
            p["first"] = p["first"] or when
        pw["wins"] += 1
        if retired:
            pl["ret"] = when
        # head-to-head (residual vs expectation, so it only shows what ratings miss)
        for a, b, r in ((w, l, 1 - esw), (l, w, -(1 - esw))):
            s, n = self.h2h.get((a, b), (0.0, 0))
            self.h2h[(a, b)] = (s + r, n + 1)
        self.n_matches += 1
        self.last_date = when


# Rating settings (tested on 2022-23 ATP + WTA results; the margin-of-victory version predicted best).
# A brand-new player starts from his ranking points instead of an average rating.
TEN_PARAMS = {
    "k_num": 250.0, "k_off": 5.0, "k_exp": 0.4, "surf_w": 0.6, "surf_n": 8.0, "surf_k": 1.0,
    "mov": 0.3, "form_decay": 0.85, "ind_n": 15.0, "h2h_n": 3.0,
    "init_a": 700.0, "init_b": 150.0, "pts_miss": 4.5,
    # Starting weights only — every build re-learns them from the last few seasons (ten_build).
    "coef": {"x": 0.52, "x_bo5": 0.20, "x_low": -0.12, "x_preslam": -0.09, "fat3": -0.01, "fat14": 0.01,
             "rust": 0.03, "hurt": -0.25, "form": -0.03, "indoor": -0.03, "travel": 0.03, "h2h": 0.4,
             "new": 0.04, "pts": 0.21, "dom": 0.5, "lefty": 0.0, "height": 0.04, "age30": -0.14, "mins3": -0.2,
             "home": 0.1, "x_minor": 0.0},
}


# How many games / sets a match goes — measured on 2022-23 tour-level matches (closing odds as the
# strength gap). sets: chance of a long match by how lopsided it is; gps: games per set from the
# lopsidedness, both players' tiebreak habit (big servers), indoor, surface and altitude;
# share: the winner's share of all games.
TEN_TOT = {
    "ATP3": {"cls": [2, 3], "coef": [-0.3831], "icpt": [-0.2528],
             "gps": {"am": -0.227, "tbx": 2.3591, "ind": 0.0656, "clay": -0.1542, "grass": 0.2575, "altk": 0.2163},
             "gps0": 9.2306, "sd": 1.32, "tbmean": 0.361, "share": (0.6404, 0.0141, -0.0949, 0.062)},
    "ATP5": {"cls": [3, 4, 5], "coef": [[0.4091], [-0.0151], [-0.3940]], "icpt": [-0.1110, 0.1335, -0.0225],
             "gps": {"am": -0.2575, "tbx": 2.326, "ind": 0.0, "clay": -0.2996, "grass": 0.2808, "altk": 0.2163},
             "gps0": 8.9981, "sd": 1.038, "tbmean": 0.363, "share": (0.6431, 0.0116, -0.0631, 0.0506)},
    "WTA3": {"cls": [2, 3], "coef": [-0.4387], "icpt": [-0.3047],
             "gps": {"am": -0.3388, "tbx": 1.5262, "ind": 0.1769, "clay": -0.1059, "grass": 0.1905, "altk": 0.0147},
             "gps0": 9.281, "sd": 1.332, "tbmean": 0.217, "share": (0.6733, 0.0193, -0.1206, 0.0738)},
}

# Match stats (aces, double faults, serve/return points, minutes, height, age, hand, country) in the
# format of Jeff Sackmann's free tennis_atp / tennis_wta files. His own repos went offline in Nov 2026;
# these are public copies (data through April 2026) + TennisMyLife's live ATP database. Licensed for
# non-commercial use (CC BY-NC-SA) — fine for a personal tool. Tried in order until one answers.
TEN_STATS_URLS = {
    "ATP": ["https://raw.githubusercontent.com/VictorSquidWei/tennis_atp/master/atp_matches_{y}.csv",
            "https://raw.githubusercontent.com/chestnutforty/tennis_atp/master/atp_matches_{y}.csv",
            "https://raw.githubusercontent.com/mikecristancho/tennis_atp/master/atp_matches_{y}.csv",
            "https://raw.githubusercontent.com/Tennismylife/TML-Database/master/{y}.csv"],
    "WTA": ["https://raw.githubusercontent.com/VictorSquidWei/tennis_wta/master/wta_matches_{y}.csv",
            "https://raw.githubusercontent.com/chestnutforty/tennis_wta/master/wta_matches_{y}.csv",
            "https://raw.githubusercontent.com/mikecristancho/tennis_wta/master/wta_matches_{y}.csv"]}
# Aces / double faults: expected = serve points × the tour's rate on that surface × his own rate^a ×
# what his opponent usually allows^b × height. Measured on 2012-24 matches, graded on 2025-26 ones it
# never saw (ATP aces: off by 2.6 a match vs 3.4 for a surface average; WTA 1.6 vs 2.0). The spread
# around it is a negative binomial (k), so over/under chances are calibrated (checked by bucket).
TEN_PROPS = {
    "ATP": {"base": {"Hard": (0.0879, 0.0377), "Clay": (0.0543, 0.0336), "Grass": (0.0978, 0.0370)},
            "ace": {"lp": 0.841, "lo": 0.787, "htz": 0.095, "lct": 0.848, "icpt": -0.013, "k": 1 / 0.079},
            "df": {"lp": 0.890, "htz": 0.033, "icpt": -0.011, "k": 1 / 0.101}, "svpg": 6.19, "ht0": 188.0},
    "WTA": {"base": {"Hard": (0.0404, 0.0527), "Clay": (0.0301, 0.0491), "Grass": (0.0473, 0.0486)},
            "ace": {"lp": 0.993, "lo": 0.761, "htz": 0.024, "lct": 0.78, "icpt": -0.018, "k": 1 / 0.164},
            "df": {"lp": 0.937, "htz": 0.032, "icpt": -0.001, "k": 1 / 0.058}, "svpg": 6.47, "ht0": 174.0}}
TEN_IOC = {"USA": "united states", "ESP": "spain", "FRA": "france", "ITA": "italy", "GER": "germany",
           "GBR": "united kingdom", "AUS": "australia", "ARG": "argentina", "SRB": "serbia", "CRO": "croatia",
           "SUI": "switzerland", "AUT": "austria", "NED": "netherlands", "BEL": "belgium", "CZE": "czech republic",
           "POL": "poland", "RUS": "russia", "CAN": "canada", "JPN": "japan", "CHN": "china", "KOR": "south korea",
           "BRA": "brazil", "CHI": "chile", "COL": "colombia", "MEX": "mexico", "POR": "portugal", "SWE": "sweden",
           "NOR": "norway", "DEN": "denmark", "FIN": "finland", "HUN": "hungary", "ROU": "romania", "BUL": "bulgaria",
           "GRE": "greece", "TUR": "turkey", "KAZ": "kazakhstan", "UKR": "ukraine", "BLR": "belarus", "SLO": "slovenia",
           "SVK": "slovakia", "BIH": "bosnia", "MNE": "montenegro", "GEO": "georgia", "ISR": "israel", "IND": "india",
           "THA": "thailand", "TPE": "chinese taipei", "HKG": "hong kong", "NZL": "new zealand", "RSA": "south africa",
           "EGY": "egypt", "TUN": "tunisia", "MAR": "morocco", "QAT": "qatar", "UAE": "united arab emirates",
           "KSA": "saudi arabia", "PER": "peru", "ECU": "ecuador", "URU": "uruguay", "PAR": "paraguay", "BOL": "bolivia",
           "MON": "monaco", "LUX": "luxembourg", "EST": "estonia", "LAT": "latvia", "LTU": "lithuania", "IRL": "ireland",
           "CYP": "cyprus", "ARM": "armenia", "UZB": "uzbekistan", "PHI": "philippines", "INA": "indonesia",
           "MDA": "moldova", "MKD": "north macedonia", "PUR": "puerto rico"}
TEN_HIST_YEARS = 9          # seasons of results the ratings are built from
TEN_FIT_YEARS = 3           # seasons the factor weights are re-learned on (each build)
TEN_MIN_EV = 0.03           # a bet must return at least 3% on average at the price you'd get
TEN_MIN_PROB = 0.30         # ... and win at least this often (no long-shot lottery tickets)
TEN_HOME_LOGIT = 0.10       # playing in his own country: a small fixed bump (~+2.5 pts at 50/50).
#                             NOT measured here — the free results don't list nationality. Literature
#                             puts tennis home advantage at a few points, so it stays small.
TEN_KALSHI_FEE = 0.07       # Kalshi's trading fee ≈ 7% × price × (1 − price) per contract
TEN_BOOKS = "pinnacle,betonlineag,lowvig,draftkings,fanduel,williamhill_us,betmgm,betrivers,bovada,novig"
TEN_SIMS = 20_000
TEN_TOTAL_MODEL_W = 0.25    # total games / game spreads: the model's share next to the books' own price.
#                             Its game counts beat a flat guess on 2023 matches but there's no free
#                             history of totals odds to prove it beats the books, so it stays a minority vote.
TEN_UD_STATS = {"games_won": "GAMES_WON", "total_games_won": "GAMES_WON", "games won": "GAMES_WON",
                "aces": "ACES", "ace": "ACES", "double_faults": "DOUBLE_FAULTS", "double faults": "DOUBLE_FAULTS",
                "double_fault": "DOUBLE_FAULTS"}
_TEN = {}                   # tour -> built model bundle
_TEN_LOCK = threading.Lock()
_TEN_STATUS = {}            # source -> (ok, note) for the data check line


def _ten_note(src, ok, note=""):
    _TEN_STATUS[src] = (bool(ok), str(note)[:140])


# ---------------------------------------------------------------- names
def _ten_norm(s):
    import re
    import unicodedata
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    s = re.sub(r"[\-'’`.]", " ", s.lower())
    return " ".join(s.split())


def _ten_td_key(td):
    """'Auger-Aliassime F.' → ('auger aliassime', 'f'); 'Wang Xiy.' → ('wang', 'x')."""
    parts = str(td or "").strip().split()
    if len(parts) < 2:
        return (_ten_norm(td), "")
    last, ini = " ".join(parts[:-1]), parts[-1]
    return (_ten_norm(last), _ten_norm(ini)[:1])


def _ten_full_keys(full):
    """Every (last name, first initial) a full name could be — both name orders."""
    t = _ten_norm(full).split()
    keys = []
    for k in range(1, len(t)):
        keys.append((" ".join(t[k:]), t[0][:1]))          # Alex | de minaur
    for k in range(1, len(t)):
        keys.append((" ".join(t[:k]), t[k][:1]))          # Wang | Xiyu (family name first)
    return keys


class TenNames:
    """Matches names from ESPN / sportsbooks / Kalshi / Underdog / tennis-data ('Sinner J.') to the
    model's players. Exact → same letters ignoring accents/hyphens → same last name + first initial
    (both name orders). Ties go to the player with more recent matches."""

    def __init__(self, model):
        self.model = model
        self.exact, self.keys = {}, {}
        for name in model.pl:
            self.exact.setdefault(_ten_norm(name), []).append(name)
            if name.strip().endswith("."):
                self.keys.setdefault(_ten_td_key(name), []).append(name)
            else:
                for k in _ten_full_keys(name)[:1] + _ten_full_keys(name)[-1:]:
                    self.keys.setdefault(k, []).append(name)
        self.cache, self.display = {}, {}

    def _pick(self, cands):
        return max(cands, key=lambda n: (self.model.pl[n]["last"] or pd.Timestamp(0), self.model.pl[n]["n"]))

    def find(self, full):
        full = str(full or "").strip()
        if not full:
            return ""
        if full in self.cache:
            return self.cache[full]
        res = full if full in self.model.pl else ""
        if not res and _ten_norm(full) in self.exact:
            res = self._pick(self.exact[_ten_norm(full)])
        if not res:
            keys = [_ten_td_key(full)] if full.endswith(".") else _ten_full_keys(full)
            for key in keys:
                c = self.keys.get(key)
                if c:
                    res = self._pick(c)
                    break
        res = res or full
        self.cache[full] = res
        if res != full and not full.endswith("."):
            self.display[res] = full
        return res

    def show(self, name):
        return self.display.get(name, name)


# ---------------------------------------------------------------- tennis-data.co.uk
def _xlsx_rows(blob):
    """Read the first sheet of an .xlsx file with nothing but the standard library."""
    import io
    import re
    import zipfile
    import xml.etree.ElementTree as ET
    z = zipfile.ZipFile(io.BytesIO(blob))
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(ns + "si"):
            shared.append("".join(t.text or "" for t in si.iter(ns + "t")))
    names = z.namelist()
    sheet = "xl/worksheets/sheet1.xml" if "xl/worksheets/sheet1.xml" in names else \
        sorted(n for n in names if n.startswith("xl/worksheets/sheet"))[0]

    def col(ref):
        letters = re.match(r"[A-Z]+", ref).group(0)
        n = 0
        for ch in letters:
            n = n * 26 + ord(ch) - 64
        return n - 1
    rows = []
    for row in ET.fromstring(z.read(sheet)).iter(ns + "row"):
        cells = {}
        for c in row.iter(ns + "c"):
            t, v = c.get("t"), c.find(ns + "v")
            if t == "s" and v is not None:
                val = shared[int(v.text)]
            elif t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(ns + "t"))
            elif v is None:
                val = None
            else:
                val = v.text
            cells[col(c.get("r"))] = val
        rows.append(cells)
    if not rows:
        return pd.DataFrame()
    head = rows[0]
    cols = [str(head.get(i) or f"c{i}").strip() for i in range(max(head) + 1)]
    data = [[r.get(i) for i in range(len(cols))] for r in rows[1:] if any(v not in (None, "") for v in r.values())]
    return pd.DataFrame(data, columns=cols)


def _ten_fetch(url, ttl_hours):
    """Download a file (cached on disk). ttl_hours=None keeps it forever."""
    import requests
    path = os.path.join(cache_dir(), "ten_" + hashlib.md5(url.encode()).hexdigest() + ".bin")
    if os.path.exists(path) and (ttl_hours is None or time.time() - os.path.getmtime(path) < ttl_hours * 3600):
        with open(path, "rb") as f:
            return f.read()
    try:
        with _HTTP_SLOTS:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
        if r.status_code == 404:
            raise FileNotFoundError(url)
        r.raise_for_status()
        blob = r.content
        NET["fetches"] += 1
    except FileNotFoundError:
        raise
    except Exception:  # noqa: BLE001 — offline: an old copy beats nothing
        if os.path.exists(path):
            with open(path, "rb") as f:
                return f.read()
        raise
    with open(path + ".tmp", "wb") as f:
        f.write(blob)
    os.replace(path + ".tmp", path)
    return blob


def _ten_norm_td(df, tour):
    """tennis-data.co.uk rows → the match table the model reads."""
    if df is None or not len(df):
        return pd.DataFrame()
    g = lambda c: df[c] if c in df.columns else pd.Series([None] * len(df))   # noqa: E731
    dates = g("Date")
    num = pd.to_numeric(dates, errors="coerce")
    d1 = pd.to_datetime(num, unit="D", origin="1899-12-30", errors="coerce")
    d2 = pd.to_datetime(dates.where(num.isna()), errors="coerce", dayfirst=False)
    date = d1.fillna(d2)
    sets = []
    for i in range(len(df)):
        s = []
        for k in range(1, 6):
            w, l_ = _num(g(f"W{k}").iloc[i]), _num(g(f"L{k}").iloc[i])
            if not (np.isnan(w) or np.isnan(l_)):
                s.append((int(w), int(l_)))
        sets.append(s)
    lvl = g("Series") if "Series" in df.columns else g("Tier")
    out = pd.DataFrame({
        "tour": tour, "date": date, "loc": g("Location").astype(str).str.strip(),
        "tourney": g("Tournament").astype(str).str.strip(), "level": lvl.astype(str),
        "court": g("Court").astype(str), "surface": g("Surface").astype(str).str.strip().str.title(),
        "rnd": g("Round").astype(str), "bo": pd.to_numeric(g("Best of"), errors="coerce").fillna(3).astype(int),
        "w": g("Winner").astype(str).str.strip(), "l": g("Loser").astype(str).str.strip(), "sets": sets,
        "comment": g("Comment").astype(str), "psw": pd.to_numeric(g("PSW"), errors="coerce"),
        "psl": pd.to_numeric(g("PSL"), errors="coerce"), "avgw": pd.to_numeric(g("AvgW"), errors="coerce"),
        "avgl": pd.to_numeric(g("AvgL"), errors="coerce"), "maxw": pd.to_numeric(g("MaxW"), errors="coerce"),
        "maxl": pd.to_numeric(g("MaxL"), errors="coerce"), "wrank": pd.to_numeric(g("WRank"), errors="coerce"),
        "lrank": pd.to_numeric(g("LRank"), errors="coerce"), "wpts": pd.to_numeric(g("WPts"), errors="coerce"),
        "lpts": pd.to_numeric(g("LPts"), errors="coerce"), "src": "td", "cw": "", "cl": "", "eid": ""})
    out = out[out["date"].notna() & (out["w"] != "") & (out["w"] != "None") & (out["l"] != "None")]
    out["surface"] = out["surface"].replace({"Carpet": "Hard", "Nan": "Hard", "None": "Hard"})
    return out


def ten_results(tour, progress=None):
    """Every tour-level result from tennis-data.co.uk for the last TEN_HIST_YEARS seasons."""
    this = _day().year
    frames, got, errs = [], [], []
    years = list(range(this - TEN_HIST_YEARS, this + 1))
    for i, y in enumerate(years):
        if progress:
            progress(0.02 + 0.25 * i / len(years), f"Tennis results {tour} {y}")
        url = f"http://www.tennis-data.co.uk/{y}{'w' if tour == 'WTA' else ''}/{y}.xlsx"
        cur = y >= this - 1 or (y == this - 1 and _day().month <= 1)
        try:
            blob = _ten_fetch(url, ttl_hours=12 if cur else None)
            try:
                raw = _xlsx_rows(blob)
            except Exception:  # noqa: BLE001
                import io
                raw = pd.read_excel(io.BytesIO(blob))
            frames.append(_ten_norm_td(raw, tour))
            got.append(y)
        except FileNotFoundError:
            if y < this:
                errs.append(f"{y} missing")
        except Exception as err:  # noqa: BLE001
            errs.append(f"{y}: {str(err)[:50]}")
    if not frames:
        _ten_note(f"results {tour}", False, "couldn't download tennis-data.co.uk " + "; ".join(errs[:3]))
        raise RuntimeError(f"Couldn't download the {tour} results file (tennis-data.co.uk). "
                           + "; ".join(errs[:3]))
    m = pd.concat(frames, ignore_index=True)
    _ten_note(f"results {tour}", True, f"{len(m):,} matches {min(got)}–{max(got)}, newest "
              f"{m['date'].max().date()}" + (f" ({'; '.join(errs[:2])})" if errs else ""))
    return m


# ---------------------------------------------------------------- the results + match-stats files
_TEN_STATS_DAY = {1: 0, 2: 2, 3: 4, 4: 6, 5: 8, 6: 10, 7: 13}
_TEN_SR = {"R128": 1, "R64": 2, "R32": 3, "R16": 4, "QF": 5, "SF": 6, "F": 7, "RR": 3, "BR": 6, "ER": 1,
           "Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0}
TEN_LEVELS = {"G": "Grand Slam", "M": "Masters 1000", "A": "ATP250", "F": "Masters Cup", "O": "Olympics",
              "D": "Davis Cup", "C": "Challenger", "PM": "WTA1000", "P": "WTA500", "I": "WTA250",
              "W": "WTA125", "T1": "WTA1000", "T2": "WTA500", "T3": "WTA250", "T4": "WTA250", "E": "Exhibition"}
# Indoor events (the free files don't say). Measured: indoor specialists are real (+0.46 weight).
TEN_INDOOR = ("paris masters", "rolex paris", "bercy", "rotterdam", "marseille", "montpellier", "vienna", "basel",
              "stockholm", "antwerp", "metz", "sofia", "astana", "nur-sultan", "tour finals", "atp finals",
              "masters cup", "next gen", "dallas", "linz", "ostrava", "st. petersburg", "st petersburg",
              "moscow", "cluj", "lyon", "belgrade", "gijon", "florence", "naples", "tel aviv", "san jose",
              "memphis", "new york open", "quebec", "luxembourg", "zhuhai", "shenzhen finals", "wta finals",
              "elite trophy", "united cup", "davis cup finals", "billie jean king")


def _ten_is_indoor(name, month=None):
    n = str(name or "").lower()
    return any(k in n for k in TEN_INDOOR)


def _ten_city(name):
    """'ATP Challenger Florence' / 'Florence CH' / 'WTA 125K Porto' → 'florence' / 'porto'."""
    import re
    n = str(name or "").lower()
    n = re.sub(r"\b(atp|wta|challenger|ch|125k?|itf|m\d+|w\d+|masters|open|international|championships?|"
               r"cup|tennis|trophy|classic|de|of|the|\d{4})\b", " ", n)
    return " ".join(re.sub(r"[^a-z ]", " ", n).split())


def ten_files(tour, progress=None, lo=0.0, hi=0.3):
    """Every match (tour level + Challengers / WTA 125 / ITF) with serve stats for the last
    TEN_HIST_YEARS seasons, from the first copy of the files that answers (TEN_STATS_URLS)."""
    import io
    this = _day().year
    kinds = [""] + (["qual_chall_"] if tour == "ATP" else ["qual_itf_"])
    frames, used, newest = [], set(), None
    years = list(range(this - TEN_HIST_YEARS, this + 1))
    for i, y in enumerate(years):
        if progress:
            progress(lo + (hi - lo) * i / len(years), f"{tour} results {y}")
        for kind in kinds:
            best = None
            for tmpl in TEN_STATS_URLS.get(tour, []):
                if kind and "TML-Database" in tmpl:
                    continue
                url = tmpl.format(y=y) if not kind else tmpl.replace("_matches_{y}", f"_matches_{kind}{{y}}").format(y=y)
                try:
                    blob = _ten_fetch(url, ttl_hours=24 if y >= this - 1 else None)
                    d = pd.read_csv(io.BytesIO(blob), low_memory=False)
                except FileNotFoundError:
                    continue
                except Exception:  # noqa: BLE001
                    continue
                if "winner_name" not in d.columns:
                    continue
                mx = pd.to_numeric(d["tourney_date"], errors="coerce").max()
                if best is None or mx > best[1] or (mx == best[1] and len(d) > len(best[0])):
                    best = (d, mx, url.split("/")[3])
            if best is not None:
                frames.append(best[0])
                used.add(best[2])
    if not frames:
        return pd.DataFrame(), set()
    t = pd.concat(frames, ignore_index=True)
    t = t[t["winner_name"].notna() & t["loser_name"].notna()]
    lv = t["tourney_level"].astype(str)
    t = t[lv != "D"]                         # Davis / BJK Cup: odd formats, home ties
    t["tdate"] = pd.to_datetime(pd.to_numeric(t["tourney_date"], errors="coerce").astype("Int64").astype(str),
                                format="%Y%m%d", errors="coerce")
    ro = t["round"].map(_TEN_SR).fillna(1)
    slam = lv.loc[t.index] == "G"
    off = np.where(slam, ro.map(_TEN_STATS_DAY).fillna(0), (ro - 1).clip(lower=0))
    lvl = t["tourney_level"].astype(str)
    out = pd.DataFrame({
        "tour": tour, "date": t["tdate"] + pd.to_timedelta(off, unit="D"),
        "loc": t["tourney_name"].astype(str).map(_ten_city), "tourney": t["tourney_name"].astype(str),
        "level": lvl.map(TEN_LEVELS).fillna(pd.Series(np.where(lvl.str.isnumeric(), "ITF", "mid"), index=lvl.index)),
        "court": np.where(t["indoor"].astype(str).str.upper().eq("I"), "Indoor", "Outdoor") if "indoor" in t.columns
        else np.where(t["tourney_name"].map(_ten_is_indoor), "Indoor", "Outdoor"),
        "surface": t["surface"].astype(str).str.title().replace({"Carpet": "Hard", "Nan": "Hard", "None": "Hard"}),
        "rnd": t["round"].astype(str), "bo": pd.to_numeric(t["best_of"], errors="coerce").fillna(3).astype(int),
        "w": t["winner_name"].astype(str), "l": t["loser_name"].astype(str),
        "sets": t["score"].astype(str).map(_ten_sets),
        "comment": np.where(t["score"].astype(str).str.contains("W/O|Walkover", case=False), "Walkover",
                            np.where(t["score"].astype(str).str.contains("RET|DEF|ABD", case=False), "Retired",
                                     "Completed")),
        "wrank": pd.to_numeric(t["winner_rank"], errors="coerce"), "lrank": pd.to_numeric(t["loser_rank"], errors="coerce"),
        "wpts": pd.to_numeric(t["winner_rank_points"], errors="coerce"),
        "lpts": pd.to_numeric(t["loser_rank_points"], errors="coerce"), "src": "files", "cw": "", "cl": "", "eid": "",
        "qual": t["round"].astype(str).str.startswith("Q").to_numpy(),
        "minutes": pd.to_numeric(t.get("minutes"), errors="coerce")})
    for p_, q_ in (("w", "winner"), ("l", "loser")):
        for c in ("svpt", "ace", "df", "1stWon", "2ndWon"):
            out[f"{p_}_{c}"] = pd.to_numeric(t.get(f"{p_}_{c}"), errors="coerce").to_numpy()
        for c in ("hand", "ht", "age", "ioc"):
            out[f"{p_}_{c}"] = t.get(f"{q_}_{c}").to_numpy() if f"{q_}_{c}" in t.columns else np.nan
    for c in ("psw", "psl", "avgw", "avgl", "maxw", "maxl"):
        out[c] = np.nan
    out = out[out["date"].notna() & (out["date"] <= _day() + pd.Timedelta(days=1))].reset_index(drop=True)
    return out, used


def _ten_sets(score):
    import re
    out = []
    for x in str(score).split():
        m = re.match(r"(\d+)-(\d+)", x)
        if m:
            out.append((int(m.group(1)), int(m.group(2))))
    return out


# ---------------------------------------------------------------- Kalshi (prices AND the results feed)
TEN_KALSHI_SERIES = {"ATP": [("KXATPMATCH", "ATP"), ("KXATPCHALLENGERMATCH", "Challenger"),
                             ("KXITFMATCH", "ITF"), ("KXITFMENMATCH", "ITF")],
                     "WTA": [("KXWTAMATCH", "WTA"), ("KXWTACHALLENGERMATCH", "WTA125"),
                             ("KXITFMATCH", "ITF"), ("KXITFWOMENMATCH", "ITF")]}


def _ten_kalshi_rules(text):
    """'... the X vs Y professional tennis match in the 2026 WTA 125K Porto Round Of 16 after ...'
    → ('WTA 125K Porto', 'Round Of 16')"""
    import re
    m = re.search(r"match in the (?:\d{4} )?(.+?) (Round Of \d+|Round \d|Quarterfinals?|Semifinals?|Finals?|"
                  r"Qualification[A-Za-z ]*?|Qualifying[A-Za-z ]*?|Group Stage|Round Robin)\b", str(text or ""))
    return (m.group(1).strip(), m.group(2).strip()) if m else ("", "")


def ten_kalshi_markets(series, status="open", since=None, max_pages=40):
    """All markets of one Kalshi series (paged). [] if the series doesn't exist."""
    out, cursor = [], None
    for _ in range(max_pages):
        params = {"series_ticker": series, "status": status, "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        if since is not None:
            params["min_close_ts"] = int(pd.Timestamp(since).tz_localize("UTC").timestamp()) \
                if pd.Timestamp(since).tzinfo is None else int(pd.Timestamp(since).timestamp())
        try:
            data = _get_json("https://api.elections.kalshi.com/trade-api/v2/markets", params,
                             ttl_hours=0.1 if status == "open" else 6)
        except Exception:  # noqa: BLE001
            break
        ms = (data or {}).get("markets", []) or []
        out += ms
        cursor = (data or {}).get("cursor")
        if not cursor or not ms:
            break
    return out


def _ten_kalshi_pairs(markets):
    """Group a series' markets into matches: [{a, b, ma, mb, event, round, time}]"""
    by_ev = {}
    for mk in markets:
        by_ev.setdefault(mk.get("event_ticker"), []).append(mk)
    out = []
    for ev, ms in by_ev.items():
        if len(ms) != 2:
            continue
        names = [m.get("yes_sub_title") or str(m.get("title") or "").replace(" wins", "").strip() for m in ms]
        if not all(names) or any("/" in n for n in names):
            continue
        event, rnd = _ten_kalshi_rules(ms[0].get("rules_primary"))
        t_ = ms[0].get("occurrence_datetime") or ms[0].get("expected_expiration_time") or ms[0].get("close_time")
        out.append({"a": names[0], "b": names[1], "ma": ms[0], "mb": ms[1], "event": event, "round": rnd,
                    "time": t_, "ticker": ev})
    return out


def _ten_kprice(m):
    f = lambda k: _num(m.get(k + "_dollars")) if m.get(k + "_dollars") is not None else _num(m.get(k)) / 100   # noqa: E731
    return {"bid": f("yes_bid"), "ask": f("yes_ask"), "last": f("last_price")}


def ten_kalshi(tour):
    """Open Kalshi match-winner markets for a tour, Challengers / WTA 125 / ITF included."""
    out, n_ok = [], 0
    for series, lvl in TEN_KALSHI_SERIES.get(tour, []):
        try:
            pairs = _ten_kalshi_pairs(ten_kalshi_markets(series, "open"))
        except Exception as err:  # noqa: BLE001
            _ten_note("kalshi", False, str(err)[:80])
            continue
        n_ok += len(pairs)
        for p in pairs:
            p["level"] = lvl
            p["series"] = series
            out.append([{"name": p["a"], **_ten_kprice(p["ma"]), "time": p["time"], "ticker": p["ma"].get("ticker")},
                        {"name": p["b"], **_ten_kprice(p["mb"]), "time": p["time"], "ticker": p["mb"].get("ticker")},
                        p])
    _ten_note(f"kalshi prices {tour}", True, f"{n_ok} open matches (tour, Challenger/125 and ITF)")
    return out


def ten_kalshi_results(tour, since):
    """Finished matches since `since` from Kalshi's settled markets — the only free feed that covers
    Challengers, WTA 125 and ITF. Winner + date + event + round (no set scores)."""
    rows = []
    for series, lvl in TEN_KALSHI_SERIES.get(tour, []):
        try:
            pairs = _ten_kalshi_pairs(ten_kalshi_markets(series, "settled", since=since, max_pages=60))
        except Exception:  # noqa: BLE001
            continue
        for p in pairs:
            ra, rb = str(p["ma"].get("result") or "").lower(), str(p["mb"].get("result") or "").lower()
            if {ra, rb} != {"yes", "no"}:
                continue                      # voided (walkover etc.)
            w, l_ = (p["a"], p["b"]) if ra == "yes" else (p["b"], p["a"])
            when = _ten_et_day(p["time"])
            if pd.isna(when):
                continue
            rows.append({"date": when, "w": w, "l": l_, "event": p["event"], "round": p["round"], "level": lvl,
                         "series": series})
    return rows


# ---------------------------------------------------------------- ESPN
_TEN_ROUND = [("qualif", 0), ("1st", 1), ("round 1", 1), ("first", 1), ("2nd", 2), ("round 2", 2),
              ("second", 2), ("3rd", 3), ("round 3", 3), ("third", 3), ("4th", 4), ("round 4", 4),
              ("round of 16", 4), ("quarter", 5), ("semi", 6), ("final", 7), ("robin", 3)]


def _ten_round_order(rnd):
    r = str(rnd or "").lower()
    for k, v in _TEN_ROUND:
        if k in r:
            return v
    return 1


def ten_espn_day(tour, day):
    """One day's singles matches on ESPN: scheduled, live and finished."""
    day = pd.Timestamp(day).normalize()
    old = day < _day() - pd.Timedelta(days=2)
    data = _get_json(f"https://site.api.espn.com/apis/site/v2/sports/tennis/{tour.lower()}/scoreboard",
                     {"dates": day.strftime("%Y%m%d")}, ttl_hours=None if old else 0.25)
    out = []
    for ev in (data or {}).get("events", []) or []:
        major = bool(ev.get("major"))
        ev_name = ev.get("name") or ev.get("shortName") or ""
        ev_venue = (ev.get("venue") or {}).get("fullName") or (ev.get("venue") or {}).get("displayName") or ""
        for grp in ev.get("groupings", []) or []:
            gname = ((grp.get("grouping") or {}).get("displayName") or "").lower()
            if "singles" not in gname:
                continue
            for c in grp.get("competitions", []) or []:
                comps = c.get("competitors", []) or []
                if len(comps) != 2:
                    continue
                comps = sorted(comps, key=lambda x: int(x.get("order") or 0))
                st = (c.get("status") or {}).get("type") or {}
                notes = " ".join(str(n.get("text") or n.get("headline") or "") for n in c.get("notes", []) or [])
                names, ctry, sets, won = [], [], [], []
                for x in comps:
                    ath = x.get("athlete") or {}
                    names.append(ath.get("displayName") or ath.get("fullName") or "")
                    ctry.append(((ath.get("flag") or {}).get("alt")) or "")
                    sets.append([(_num(ls.get("value")), ls.get("tiebreak")) for ls in x.get("linescores", []) or []])
                    won.append(bool(x.get("winner")))
                if not all(names) or any("/" in n for n in names):
                    continue
                venue = (c.get("venue") or {}).get("fullName") or ev_venue
                stname = str(st.get("name") or "").upper()
                low = notes.lower()
                walk = "WALKOVER" in stname or "w/o" in low or "walkover" in low
                ret = ("RETIRED" in stname or " ret" in low or "retired" in low or "abandon" in low) and not walk
                start = c.get("date") or c.get("startDate") or ev.get("date")
                out.append({
                    "id": str(c.get("id") or ""), "tour": tour, "start": start, "event": ev_name, "major": major,
                    "round": ((c.get("round") or {}).get("displayName")) or "", "venue": venue,
                    "court": (c.get("venue") or {}).get("court") or c.get("court") or "",
                    "a": names[0], "b": names[1], "ca": ctry[0], "cb": ctry[1],
                    "sets_a": [s[0] for s in sets[0]], "sets_b": [s[0] for s in sets[1]],
                    "completed": bool(st.get("completed")), "state": st.get("state") or "",
                    "status": st.get("description") or st.get("detail") or "", "winner": 0 if won[0] else 1 if won[1] else -1,
                    "walkover": walk, "retired": ret, "notes": notes})
    return out


def _ten_et_day(ts):
    try:
        return pd.Timestamp(ts).tz_convert("America/New_York").tz_localize(None).normalize()
    except (TypeError, ValueError):
        try:
            return pd.Timestamp(ts).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize()
        except Exception:  # noqa: BLE001
            return pd.NaT


def ten_espn_range(tour, start, end):
    """Matches from start..end (ET days), each once."""
    seen, out = set(), []
    d = pd.Timestamp(start).normalize()
    while d <= pd.Timestamp(end).normalize():
        try:
            for m in ten_espn_day(tour, d):
                if m["id"] and m["id"] not in seen:
                    seen.add(m["id"])
                    out.append(m)
        except Exception as err:  # noqa: BLE001
            _ten_note(f"espn {tour}", False, str(err)[:80])
        d += pd.Timedelta(days=1)
    return out


# ---------------------------------------------------------------- event info (surface etc.)
def _ten_event_info(hist, venue, event, when, major, tour, rnd=""):
    """Surface, indoor, level and best-of for an ESPN match, from the same city's results in past
    years (closest week of the year — Paris in May is clay, in November it's indoor hard)."""
    city = str(venue or "").split(",")[0].strip()
    country = ",".join(str(venue or "").split(",")[1:]).strip()
    ev = str(event or "").lower()
    when = pd.Timestamp(when) if when is not None and not pd.isna(when) else _day()
    surface = indoor = level = None
    alt = TEN_VENUES.get(city, ("", 0))[1]
    if not country:
        country = TEN_VENUES.get(city, ("", 0))[0]
    if hist is not None and len(hist) and city:
        h = hist[hist["loc"].str.lower() == city.lower()]
        if len(h):
            doy = when.dayofyear
            dd = (h["date"].dt.dayofyear - doy).abs()
            dd = np.minimum(dd, 365 - dd)
            near = h[dd <= 28]
            if len(near):
                row = near.sort_values("date").iloc[-1]
                surface, level = row["surface"], row["level"]
                indoor = str(row["court"]).lower().startswith("indoor")
    if surface is None:
        if "roland" in ev or "french open" in ev:
            surface, indoor, level = "Clay", False, "Grand Slam"
        elif "wimbledon" in ev:
            surface, indoor, level = "Grass", False, "Grand Slam"
        elif "australian open" in ev or "us open" in ev:
            surface, indoor, level = "Hard", False, "Grand Slam"
        else:
            mo, dy = when.month, when.day
            if (mo == 4) or (mo == 5) or (mo == 6 and dy <= 7) or (mo == 7 and 13 <= dy <= 31 and
                                                                     ten_region(country) == "Europe"):
                surface = "Clay"
            elif (mo == 6 and dy > 7) or (mo == 7 and dy <= 12):
                surface = "Grass"
            else:
                surface = "Hard"
            indoor = mo in (1, 2, 10, 11, 12) and ten_region(country) == "Europe"
            level = "Grand Slam" if major else "mid"
    if major:
        level = "Grand Slam"
    qual = "qualif" in str(rnd).lower()
    bo = 5 if ((major or level == "Grand Slam") and tour == "ATP" and not qual) else 3
    return {"surface": surface or "Hard", "indoor": bool(indoor), "level": level or "mid", "bo": bo,
            "city": city, "country": country, "region": ten_region(country), "alt": alt}


# ---------------------------------------------------------------- build + learn
def _ten_attach_odds(hist, td):
    """Closing odds from tennis-data.co.uk (tour level, when the site lets us in) onto the results,
    so the model-vs-market weights can be learned. Matched on last name + initial, ±16 days."""
    if td is None or not len(td):
        return hist, 0
    idx = {}
    for r in td.itertuples():
        idx.setdefault((_ten_td_key(r.w), _ten_td_key(r.l)), []).append(r)
    hit = 0
    cols = {c: hist[c].to_numpy(copy=True) for c in ("psw", "psl", "avgw", "avgl", "maxw", "maxl")}
    for i, (w, l_, d) in enumerate(zip(hist["w"].to_numpy(), hist["l"].to_numpy(), hist["date"].to_numpy())):
        found = None
        for kw in _ten_full_keys(w)[:2]:
            for kl in _ten_full_keys(l_)[:2]:
                for r in idx.get((kw, kl), []):
                    if abs((pd.Timestamp(d) - r.date).days) <= 16:
                        found = r
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is not None:
            hit += 1
            for c in cols:
                cols[c][i] = getattr(found, c)
    for c, v in cols.items():
        hist[c] = v
    return hist, hit


def _ten_gap(tour, hist):
    """Results newer than the files (they stop in spring 2026): ESPN for tour-level scores over the last
    3 weeks, Kalshi's settled markets for everything since (Challengers, WTA 125 and ITF included)."""
    top = hist[~hist["level"].isin(["Challenger", "ITF", "WTA125"])]
    newest = top["date"].max() if len(top) else _day() - pd.Timedelta(days=365)
    m0 = TennisModel()
    for n_ in pd.unique(pd.concat([hist["w"], hist["l"]])):
        m0._get(n_)["n"] = 1
    names = TenNames(m0)
    known = set(m0.pl)
    have = {}
    for r in hist[hist["date"] >= newest - pd.Timedelta(days=10)].itertuples():
        have.setdefault(frozenset((r.w, r.l)), []).append(r.date)
    add = []

    def base_row(w, l_, when, info, rnd, event, level, src):
        return {"tour": tour, "date": when, "loc": info["city"].lower(), "tourney": event, "level": level,
                "court": "Indoor" if info["indoor"] else "Outdoor", "surface": info["surface"], "rnd": rnd,
                "bo": info["bo"], "w": w, "l": l_, "sets": [], "comment": "Completed", "wrank": np.nan,
                "lrank": np.nan, "wpts": np.nan, "lpts": np.nan, "src": src, "cw": "", "cl": "", "eid": "",
                "qual": "qualif" in str(rnd).lower(), "minutes": np.nan}
    # Kalshi: everything since the files end
    n_k = 0
    try:
        for k in ten_kalshi_results(tour, newest - pd.Timedelta(days=3)):
            w, l_ = names.find(k["w"]), names.find(k["l"])
            if k["level"] == "ITF" and w not in known and l_ not in known:
                continue                       # ITF series mixes men and women — keep only this tour's players
            key = frozenset((w, l_))
            if any(abs((k["date"] - d).days) <= 3 for d in have.get(key, [])):
                continue
            info = _ten_event_info(hist, _ten_city(k["event"]), k["event"], k["date"], False, tour, k["round"])
            lvl = k["level"] if k["level"] != "ATP" and k["level"] != "WTA" else info["level"]
            add.append(base_row(w, l_, k["date"], info, k["round"], k["event"], lvl, "kalshi"))
            have.setdefault(key, []).append(k["date"])
            n_k += 1
        _ten_note(f"kalshi results {tour}", True, f"{n_k} results since {newest.date()} (all levels)")
    except Exception as err:  # noqa: BLE001
        _ten_note(f"kalshi results {tour}", False, str(err)[:80])
    # ESPN: real set scores for the last 3 weeks of tour-level matches (fatigue, margins, tiebreaks)
    n_e = 0
    try:
        end = _day()
        for m in ten_espn_range(tour, end - pd.Timedelta(days=21), end):
            if not m["completed"] or m["winner"] < 0 or m["walkover"]:
                continue
            a, b = names.find(m["a"]), names.find(m["b"])
            when = _ten_et_day(m["start"])
            if pd.isna(when):
                continue
            key = frozenset((a, b))
            pairs = [(int(x), int(y)) for x, y in zip(m["sets_a"], m["sets_b"]) if not (np.isnan(x) or np.isnan(y))]
            w, l_ = (a, b) if m["winner"] == 0 else (b, a)
            sets = pairs if m["winner"] == 0 else [(y, x) for x, y in pairs]
            dup = [i for i, r in enumerate(add) if frozenset((r["w"], r["l"])) == key and abs((r["date"] - when).days) <= 3]
            if any(abs((when - d).days) <= 3 for d in have.get(key, [])) and not dup:
                continue
            info = _ten_event_info(hist, m["venue"], m["event"], when, m["major"], tour, m["round"])
            row = base_row(w, l_, when, info, m["round"], m["event"], info["level"], "espn")
            row.update(sets=sets, comment="Retired" if m["retired"] else "Completed", eid=m["id"],
                       cw=m["ca"] if m["winner"] == 0 else m["cb"], cl=m["cb"] if m["winner"] == 0 else m["ca"])
            if dup:
                add[dup[0]] = row
            else:
                add.append(row)
                have.setdefault(key, []).append(when)
            n_e += 1
        _ten_note(f"espn {tour}", True, f"{n_e} recent tour-level scores")
    except Exception as err:  # noqa: BLE001
        _ten_note(f"espn {tour}", False, str(err)[:80])
    if add:
        hist = pd.concat([hist, pd.DataFrame(add)], ignore_index=True)
    return hist


TEN_BLEND_DEFAULT = {"lm": 1.03, "z": 0.03}   # measured on 2022-23 closing odds (15-year ATP test)
TEN_FIT_LEVELS_SKIP = ("ITF",)                # too thin / too noisy to learn weights from


def _ten_train(tour, hist, progress=None):
    """Run every match through the ratings and the serve memory in date order, keeping each match's
    pre-match factors for the last TEN_FIT_YEARS seasons, then learn the factor weights and (when
    closing odds are available) how much to trust the model next to the market."""
    from sklearn.linear_model import LogisticRegression
    hist = hist.copy()
    hist["ro"] = hist["rnd"].map(_ten_round_order)
    hist = hist.sort_values(["date", "ro"], kind="stable").reset_index(drop=True)
    M = TennisModel({"tour": tour})
    fit_from = _day() - pd.Timedelta(days=int(365.25 * TEN_FIT_YEARS))
    rng = np.random.default_rng(7)
    rows = []
    n = len(hist)
    recs = hist.to_dict("records")
    for i, r in enumerate(recs):
        if progress and i % 5000 == 0:
            progress(0.35 + 0.5 * i / max(n, 1), f"Rating {tour} players — {i:,} of {n:,} matches")
        cty = TEN_VENUES.get(str(r["loc"]).title(), ("", 0))[0]
        reg = ten_region(cty)
        indoor = str(r["court"]).lower().startswith("indoor")
        M.set_rank(r["w"], r["wrank"], r["wpts"])
        M.set_rank(r["l"], r["lrank"], r["lpts"])
        walk = str(r["comment"]).lower().startswith(("walk", "award", "cancel"))
        if r["date"] >= fit_from and not walk and not r.get("qual") and r["level"] not in TEN_FIT_LEVELS_SKIP:
            flip = rng.random() < 0.5
            a, b = (r["l"], r["w"]) if flip else (r["w"], r["l"])
            f, _ = M.features(a, b, r["date"], r["surface"], indoor, r["bo"], r["level"], reg, country=cty)
            o1, o2 = (r["psl"], r["psw"]) if flip else (r["psw"], r["psl"])
            if not (o1 > 1 and o2 > 1):
                o1, o2 = (r["avgl"], r["avgw"]) if flip else (r["avgw"], r["avgl"])
            mk = (1 / o1) / (1 / o1 + 1 / o2) if (o1 > 1 and o2 > 1) else np.nan
            av1, av2 = (r["avgl"], r["avgw"]) if flip else (r["avgw"], r["avgl"])
            mx1, mx2 = (r["maxl"], r["maxw"]) if flip else (r["maxw"], r["maxl"])
            rows.append(f | {"y": 0.0 if flip else 1.0, "mk": mk, "date": r["date"], "avg_a": av1, "avg_b": av2,
                             "max_a": mx1, "max_b": mx2, "lvl": r["level"]})
        M.update(r["w"], r["l"], r["date"], r["surface"], indoor, r["bo"], r["level"], reg, r["sets"], r["comment"])
        if r["src"] == "files":
            M.serve_update({"surface": r["surface"], "w": r["w"], "l": r["l"], "date": r["date"], "loc": r["loc"],
                            "ret": r["comment"] != "Completed", "minutes": r.get("minutes"),
                            **{k: r.get(k) for k in r if k[:2] in ("w_", "l_")}})
    d = pd.DataFrame(rows)
    feats = list(TEN_PARAMS["coef"].keys())
    stats = {"n_fit": len(d), "tour": tour, "n_hist": n,
             "newest": str(hist["date"].max().date()) if n else "", "n_odds": int(d["mk"].notna().sum()) if len(d) else 0}
    coef = dict(TEN_PARAMS["coef"])
    blend = dict(TEN_BLEND_DEFAULT)
    ll = lambda yy, pp: float(-np.mean(yy * np.log(np.clip(pp, 1e-6, 1 - 1e-6))      # noqa: E731
                                       + (1 - yy) * np.log(np.clip(1 - pp, 1e-6, 1 - 1e-6))))

    def fit_w(df_):
        lr = LogisticRegression(fit_intercept=False, C=1.0, max_iter=3000)
        lr.fit(df_[feats].to_numpy(), df_["y"].to_numpy())
        return dict(zip(feats, lr.coef_[0].astype(float)))

    def fit_blend(df_, cf):
        q = df_[df_["mk"].between(0.01, 0.99)]
        if len(q) < 800:
            return dict(TEN_BLEND_DEFAULT)
        z = q[feats].to_numpy() @ np.array([cf[k] for k in feats])
        X = np.c_[np.log(q["mk"] / (1 - q["mk"])), z]
        lm_, z_ = (float(v) for v in LogisticRegression(fit_intercept=False, C=1.0, max_iter=3000)
                   .fit(X, q["y"].to_numpy()).coef_[0])
        return {"lm": float(np.clip(lm_, 0.7, 1.3)), "z": float(max(z_, 0.0))}

    if len(d) >= 1500:
        cut = d["date"].max() - pd.Timedelta(days=365)
        tr, te = d[d["date"] < cut], d[d["date"] >= cut]
        if len(tr) >= 1000 and len(te) >= 300:
            c_tr = fit_w(tr)
            b_tr = fit_blend(tr, c_tr)
            zt = te[feats].to_numpy() @ np.array([c_tr[k] for k in feats])
            pm = 1 / (1 + np.exp(-zt))
            y = te["y"].to_numpy()
            top = ~te["lvl"].isin(["Challenger", "ITF", "WTA125"]).to_numpy()
            ok = te["mk"].between(0.01, 0.99).to_numpy()
            mk = te["mk"].to_numpy()
            pb = pm.copy()
            if ok.any():
                pb[ok] = 1 / (1 + np.exp(-(b_tr["lm"] * np.log(mk[ok] / (1 - mk[ok])) + b_tr["z"] * zt[ok])))
            stats.update(test_n=int(len(te)), test_from=str(cut.date()), acc_model=float(((pm > .5) == y).mean()),
                         acc_top=float(((pm[top] > .5) == y[top]).mean()) if top.any() else np.nan,
                         acc_minor=float(((pm[~top] > .5) == y[~top]).mean()) if (~top).any() else np.nan,
                         n_top=int(top.sum()), n_minor=int((~top).sum()),
                         ll_model=ll(y, pm), ll_model_mk=ll(y[ok], pm[ok]) if ok.any() else np.nan,
                         ll_mkt=ll(y[ok], mk[ok]) if ok.any() else np.nan,
                         ll_blend=ll(y[ok], pb[ok]) if ok.any() else np.nan,
                         acc_mkt=float(((mk[ok] > .5) == y[ok]).mean()) if ok.any() else np.nan,
                         acc_model_mk=float(((pm[ok] > .5) == y[ok]).mean()) if ok.any() else np.nan,
                         n_mk=int(ok.sum()), blend_test=b_tr)
            for lbl, c1, c2 in (("avg", "avg_a", "avg_b"), ("best", "max_a", "max_b")):
                o_a, o_b = te[c1].to_numpy(float), te[c2].to_numpy(float)
                prof, nb = 0.0, 0
                for i_ in range(len(te)):
                    if not (o_a[i_] > 1 and o_b[i_] > 1):
                        continue
                    for side, odd, pr in ((1.0, o_a[i_], pb[i_]), (0.0, o_b[i_], 1 - pb[i_])):
                        if pr * odd - 1 >= TEN_MIN_EV and pr >= TEN_MIN_PROB:
                            nb += 1
                            prof += (odd - 1) if y[i_] == side else -1.0
                stats[f"roi_{lbl}"] = (prof / nb) if nb else np.nan
                stats[f"bets_{lbl}"] = nb
        coef = fit_w(d)
        blend = fit_blend(d, coef)
    stats["coef"] = coef
    stats["blend"] = blend
    return M, coef, blend, stats


def ten_build(tour, progress=None, force=False):
    """Ratings + serve memory + learned weights for one tour. Rebuilt every 4 hours, saved for the day."""
    import pickle
    tour = tour.upper()
    with _TEN_LOCK:
        b = _TEN.get(tour)
        if b and not force and time.time() - b["t"] < 4 * 3600:
            return b
        path = os.path.join(cache_dir(), f"tennis3_{tour}_{_day().date()}.pkl")
        if not force and os.path.exists(path) and time.time() - os.path.getmtime(path) < 4 * 3600:
            try:
                with open(path, "rb") as f:
                    b = pickle.load(f)
                b["t"] = os.path.getmtime(path)
                _TEN[tour] = b
                return b
            except Exception:  # noqa: BLE001
                pass
        hist, used = ten_files(tour, progress)
        if len(hist):
            _ten_note(f"match files {tour}", True, f"{len(hist):,} matches incl. Challengers/ITF, files through "
                      f"{hist['date'].max().date()} (from {', '.join(sorted(used))})")
        try:
            td = ten_results(tour, progress)
        except Exception as err:  # noqa: BLE001
            td = None
            _ten_note(f"odds history {tour}", False, "tennis-data.co.uk refused the download "
                      f"({str(err)[:60]}) — using the measured model-vs-market weights instead")
        if not len(hist):
            if td is None:
                raise RuntimeError(f"Couldn't download any {tour} results. Try again in a few minutes.")
            hist = td.assign(qual=False, minutes=np.nan)
            _ten_note(f"serve stats {tour}", False, "match-stats files unreachable — running without serve stats")
        else:
            hist, hit = _ten_attach_odds(hist, td)
            if td is not None:
                _ten_note(f"odds history {tour}", True, f"closing odds matched to {hit:,} matches")
        hist = _ten_gap(tour, hist)
        if progress:
            progress(0.35, f"Rating {tour} players…")
        M, coef, blend, stats = _ten_train(tour, hist, progress)
        M.P["coef"] = coef
        b = {"t": time.time(), "model": M, "coef": coef, "blend": blend, "stats": stats,
             "hist": hist[["loc", "date", "surface", "level", "court"]].copy(), "names": None}
        try:
            with open(path + ".tmp", "wb") as f:
                pickle.dump(b, f)
            os.replace(path + ".tmp", path)
            import glob as _glob
            for old_ in _glob.glob(os.path.join(cache_dir(), f"tennis*_{tour}_*.pkl")):
                if old_ != path:
                    os.remove(old_)
        except Exception:  # noqa: BLE001
            pass
        _TEN[tour] = b
        return b


def _ten_names(b):
    if b.get("names") is None:
        b["names"] = TenNames(b["model"])
    return b["names"]


# ---------------------------------------------------------------- markets
def _ten_sports_keys(tour):
    try:
        sp = _odds_get("/sports", {}, ttl_hours=6)
    except Exception as err:  # noqa: BLE001
        _ten_note("odds", False, str(err)[:80])
        return []
    return [s["key"] for s in sp or [] if str(s.get("key", "")).startswith(f"tennis_{tour.lower()}")
            and s.get("active", True)]


def ten_book_odds(tour):
    """Match winner, game spread and total games from ~10 books (incl. Pinnacle) for every tennis
    event The Odds API carries right now. 3 credits per tournament, kept for an hour."""
    if not odds_key():
        _ten_note("odds", False, "no Odds API key — sportsbook check off")
        return []
    out = []
    for k in _ten_sports_keys(tour):
        try:
            data = _odds_get(f"/sports/{k}/odds", {"bookmakers": TEN_BOOKS, "markets": "h2h,spreads,totals",
                                                    "oddsFormat": "american"}, ttl_hours=1)
        except Exception as err:  # noqa: BLE001
            _ten_note("odds", False, f"{k}: {str(err)[:60]}")
            continue
        for ev in data or []:
            out.append(ev | {"_key": k})
    if out:
        _ten_note("odds", True, f"{len(out)} {tour} matches priced by the books")
    return out


def _amer_to_dec(a):
    a = _num(a)
    if np.isnan(a) or a == 0:
        return np.nan
    return 1 + (a / 100 if a > 0 else 100 / abs(a))


def _dec_to_amer(d):
    if not d or np.isnan(d) or d <= 1:
        return np.nan
    return round((d - 1) * 100) if d >= 2 else round(-100 / (d - 1))


def _fmt_amer(a):
    return "—" if a is None or np.isnan(a) else f"{int(a):+d}"


def _ten_market_for(a, b, names, books, kalshi):
    """Everything the markets say about A vs B (A = first player)."""
    out = {"books": [], "fair_a": np.nan, "n_books": 0, "sharp": False, "best_a": None, "best_b": None,
           "kalshi": None, "totals": [], "spreads": []}
    key = frozenset((a, b))
    for ev in books:
        h, aw = names.find(ev.get("home_team")), names.find(ev.get("away_team"))
        if frozenset((h, aw)) != key:
            continue
        out["start"] = ev.get("commence_time")
        probs, wts = [], []
        for bk in ev.get("bookmakers", []) or []:
            bkey = bk.get("key")
            for mkt in bk.get("markets", []) or []:
                oc = mkt.get("outcomes", []) or []
                if mkt.get("key") == "h2h" and len(oc) == 2:
                    pa_ = {names.find(o.get("name")): _num(o.get("price")) for o in oc}
                    if a in pa_ and b in pa_:
                        pr = _devig(pa_[a], pa_[b])
                        if not np.isnan(pr):
                            probs.append(pr)
                            wts.append(_book_w(bkey))
                            out["sharp"] |= bkey in ("pinnacle", "betonlineag", "lowvig", "novig")
                        out["books"].append((bk.get("title") or bkey, pa_[a], pa_[b]))
                        for side, nm in (("best_a", a), ("best_b", b)):
                            if out[side] is None or _amer_to_dec(pa_[nm]) > _amer_to_dec(out[side][1]):
                                out[side] = (bk.get("title") or bkey, pa_[nm])
                elif mkt.get("key") == "totals":
                    ov = [o for o in oc if str(o.get("name")).lower() == "over"]
                    un = [o for o in oc if str(o.get("name")).lower() == "under"]
                    if ov and un and _num(ov[0].get("point")) == _num(un[0].get("point")):
                        out["totals"].append((bk.get("title") or bkey, _num(ov[0].get("point")),
                                              _num(ov[0].get("price")), _num(un[0].get("price")), _book_w(bkey)))
                elif mkt.get("key") == "spreads" and len(oc) == 2:
                    sp = {names.find(o.get("name")): (_num(o.get("point")), _num(o.get("price"))) for o in oc}
                    if a in sp and b in sp:
                        out["spreads"].append((bk.get("title") or bkey, sp[a][0], sp[a][1], sp[b][1], _book_w(bkey)))
        if probs:
            out["fair_a"] = _wmedian(probs, wts)
            out["n_books"] = len(probs)
        break
    for ev in kalshi:
        nm = {names.find(x["name"]): x for x in ev[:2]}
        if set(nm) == set(key):
            ka, kb = nm[a], nm[b]
            mid_a = np.nan
            if ka["bid"] > 0 and 0 < ka["ask"] < 1:
                mid_a = (ka["bid"] + ka["ask"]) / 2
            elif kb["bid"] > 0 and 0 < kb["ask"] < 1:
                mid_a = 1 - (kb["bid"] + kb["ask"]) / 2
            elif 0 < ka["last"] < 1:
                mid_a = ka["last"]
            out["kalshi"] = {"a": ka, "b": kb, "mid_a": mid_a, "start": ka["time"]}
            break
    return out


# ---------------------------------------------------------------- the match card
def _ten_sim(p, tour, bo, info, tb_a, tb_b, n=TEN_SIMS, seed=11):
    """Plays the match out n times: who wins, how many sets, how many games each player wins."""
    key = f"{tour}{bo}" if f"{tour}{bo}" in TEN_TOT else f"{tour}3"
    T = TEN_TOT.get(key) or TEN_TOT["ATP3"]
    rng = np.random.default_rng(seed)
    p = float(np.clip(p, 0.01, 0.99))
    lm = math.log(p / (1 - p))
    am = abs(lm)
    win = rng.random(n) < p
    cls = np.array(T["cls"])
    if len(cls) == 2:
        p_long = 1 / (1 + math.exp(-(T["icpt"][0] + T["coef"][0] * am)))
        k = np.where(rng.random(n) < p_long, cls[1], cls[0])
    else:
        lo = np.array([T["icpt"][i] + T["coef"][i][0] * am for i in range(len(cls))])
        pr = np.exp(lo - lo.max())
        pr /= pr.sum()
        k = rng.choice(cls, size=n, p=pr)
    need = bo // 2 + 1
    tbx = tb_a + tb_b
    G = T["gps"]
    alt = info.get("alt", 0) / 1000
    mu = T["gps0"] + G["am"] * am + G["tbx"] * tbx + G["ind"] * (1 if info.get("indoor") else 0) \
        + G["clay"] * (info.get("surface") == "Clay") + G["grass"] * (info.get("surface") == "Grass") + G["altk"] * alt
    gps = mu + rng.normal(0, T["sd"], n)
    total = np.clip(np.round(k * gps), 6 * need, 13 * k).astype(int)
    c0, c1, c2, sd = T["share"]
    lm_w = np.where(win, lm, -lm)
    share = c0 + c1 * lm_w + c2 * (k - need) + rng.normal(0, sd, n)
    gw = np.clip(np.round(total * np.clip(share, 0.3, 1.0)), 6 * need, total).astype(int)
    ga = np.where(win, gw, total - gw)
    gb = total - ga
    return {"win": win, "sets": k, "total": total, "total_arr": total, "ga": ga, "gb": gb, "need": need,
            "exp_total": float(total.mean()),
            "exp_ga": float(ga.mean()), "exp_gb": float(gb.mean())}


def _p_over(x, line):
    """(over, under) chance for a whole-number count against a line; a push (exact) counts for neither."""
    x = np.asarray(x)
    return float((x > line).mean()), float((x < line).mean())


def _ten_ev(prob, dec):
    return prob * dec - 1 if dec and dec > 1 else np.nan


def ten_predict(tour, a, b, when=None, surface=None, indoor=None, bo=None, level=None, venue="", event="",
                major=False, ca="", cb="", rnd="", books=None, kalshi=None, ud=None, lines=None, espn_id="",
                start=None):
    """The full card for one match: chance, every factor, totals and the bets worth making."""
    tour = tour.upper()
    bnd = ten_build(tour)
    M, names = bnd["model"], _ten_names(bnd)
    A, B = names.find(a), names.find(b)
    when = pd.Timestamp(when).normalize() if when is not None else _day()
    info = _ten_event_info(bnd["hist"], venue, event, when, major, tour, rnd)
    if surface and surface != "Auto":
        info["surface"] = surface
    if indoor is not None:
        info["indoor"] = bool(indoor)
    if bo:
        info["bo"] = int(bo)
    if level:
        info["level"] = level
    f, inf = M.features(A, B, when, info["surface"], info["indoor"], info["bo"], info["level"], info["region"],
                        country=info["country"], ca=ca, cb=cb)
    coef = bnd["coef"]
    z = sum(coef.get(k, 0) * v for k, v in f.items())
    home = 0.0
    z_all = z
    p_model = 1 / (1 + math.exp(-z_all))
    mkt = _ten_market_for(A, B, names, books or [], kalshi or [])
    fair_mkt = mkt["fair_a"]
    src = "books"
    if np.isnan(fair_mkt) and mkt["kalshi"] and not np.isnan(mkt["kalshi"]["mid_a"]):
        fair_mkt, src = mkt["kalshi"]["mid_a"], "Kalshi"
    if not np.isnan(fair_mkt) and 0.01 < fair_mkt < 0.99:
        bl = bnd["blend"]
        zz = bl["lm"] * math.log(fair_mkt / (1 - fair_mkt)) + bl["z"] * z_all
        p = 1 / (1 + math.exp(-zz))
    else:
        p, src = p_model, "model only"
    # every factor's push, in points of win chance
    parts = []

    def push(dz):
        return p_model - 1 / (1 + math.exp(-(z_all - dz)))
    sA, sB = names.show(A), names.show(B)
    sv = lambda x: f"{x:,.0f}"   # noqa: E731
    desc = {
        "x": f"{info['surface']} rating: {sA} {sv(inf['ra'])} vs {sB} {sv(inf['rb'])}",
        "pts": "Ranking points" + (f": {M.pl[A]['pts']:,.0f} vs {M.pl[B]['pts']:,.0f}"
                                   if M.pl[A]["pts"] > 0 and M.pl[B]["pts"] > 0 else ""),
        "x_bo5": "Best of 5 sets — the better player's edge grows over a longer match",
        "x_low": "Smaller event (250-level): favorites lose more often than ratings say",
        "x_preslam": "Warm-up week before a Slam: favorites coast or pull out more",
        "fat3": f"Games played the last 3 days: {sA} {inf['g3a']} vs {sB} {inf['g3b']}",
        "fat14": f"Games played 4–14 days ago: {sA} {inf['g14a']} vs {sB} {inf['g14b']}",
        "rust": "Time off: " + ", ".join(f"{nm} last played {(when - d).days} days ago" for nm, d in
                                         ((sA, inf["lasta"]), (sB, inf["lastb"])) if d is not None and (when - d).days > 21),
        "hurt": "Injury flag: " + ", ".join(f"{nm} retired/withdrew {d.date()}" for nm, d in
                                            ((sA, inf["reta"]), (sB, inf["retb"])) if d is not None and 0 <= (when - d).days <= 60),
        "form": f"Recent form vs expectation: {sA} {inf['forma']:+.2f} / {sB} {inf['formb']:+.2f} per match",
        "indoor": ("Indoors" if info["indoor"] else "Outdoors") + f": indoor record beyond rating {sA} "
                  f"{inf['inda']:+.2f} / {sB} {inf['indb']:+.2f}",
        "travel": "Jet lag: " + ", ".join(f"{nm} came from another continent in the last 10 days" for nm, v in
                                          ((sA, f['travel'] > 0), (sB, f['travel'] < 0)) if v),
        "h2h": f"Head-to-head beyond what ratings expect ({inf['h2h_n']} meetings)",
        "new": "Few tour-level matches on record — rating less certain",
        "dom": f"Serve + return points won vs tour average: {sA} {inf['sva']['dom'] * 100:+.1f} / "
               f"{sB} {inf['svb']['dom'] * 100:+.1f} pts per 100",
        "lefty": "Lefty vs righty",
        "height": "Height (bigger serve)" + (f": {inf['sva']['ht']:.0f} vs {inf['svb']['ht']:.0f} cm"
                                             if inf['sva']['ht'] == inf['sva']['ht'] and inf['svb']['ht'] == inf['svb']['ht'] else ""),
        "age30": "Age past 30" + (f": {inf['agea']:.0f} vs {inf['ageb']:.0f}" if inf['agea'] == inf['agea'] and inf['ageb'] == inf['ageb'] else ""),
        "mins3": "Minutes on court the last 3 days",
        "home": f"Home crowd ({info['country']})",
        "x_minor": "Challenger / 125 / ITF level: ratings are noisier here",
    }
    for k, v in f.items():
        dz = coef.get(k, 0) * v
        if abs(dz) < 1e-9:
            continue
        pp = push(dz)
        if abs(pp) >= 0.004:
            parts.append((sA if pp > 0 else sB, desc.get(k, k), pp, k))
    if home:
        pp = push(home)
        parts.append((sA if pp > 0 else sB, f"Home crowd ({info['country']}) — small estimate, not measured", pp, "home"))
    parts.sort(key=lambda x: -abs(x[2]))
    # totals / games
    na, nb = M.pl.get(A, {}).get("sets", 0), M.pl.get(B, {}).get("sets", 0)
    T = TEN_TOT.get(f"{tour}{info['bo']}", TEN_TOT.get(f"{tour}3"))
    tbm = T["tbmean"] / 2
    tb_a = (M.pl[A]["tb"] + tbm * 20) / (na + 20) if A in M.pl else tbm
    tb_b = (M.pl[B]["tb"] + tbm * 20) / (nb + 20) if B in M.pl else tbm
    sim = _ten_sim(p, tour, info["bo"], info, tb_a, tb_b)
    need = sim["need"]
    set_probs = {}
    for k in sorted(set(sim["sets"].tolist())):
        lose = k - need
        set_probs[f"{sA} {need}-{lose}"] = float(((sim["sets"] == k) & sim["win"]).mean())
        set_probs[f"{sB} {need}-{lose}"] = float(((sim["sets"] == k) & ~sim["win"]).mean())
    bets = []

    def add(market, pick, line, prob, price_dec, where, note="", key=None, label=None, ud=False):
        ev = _ten_ev(prob, price_dec) if price_dec else np.nan
        ok = (not ud and not np.isnan(ev) and ev >= TEN_MIN_EV and prob >= TEN_MIN_PROB) or \
             (ud and prob >= BREAK_EVEN.get("2-pick power", 0.577))
        bets.append({"market": market, "pick": pick, "line": line, "prob": float(prob), "dec": price_dec, "who": key,
                     "amer": _dec_to_amer(price_dec) if price_dec else np.nan, "where": where, "ev": ev,
                     "ok": bool(ok), "note": note, "label": label or f"{pick} {market}", "ud": ud})
    # winner — best sportsbook price and Kalshi
    for side, nm, pr in (("best_a", sA, p), ("best_b", sB, 1 - p)):
        if mkt[side]:
            add("ML", nm, mkt[side][1], pr, _amer_to_dec(mkt[side][1]), mkt[side][0], label=f"{nm} to win")
    if mkt["kalshi"]:
        for k_, nm, pr in (("a", sA, p), ("b", sB, 1 - p)):
            ask = mkt["kalshi"][k_]["ask"]
            if 0 < ask < 1:
                cost = ask + TEN_KALSHI_FEE * ask * (1 - ask)
                add("ML", nm, _dec_to_amer(1 / cost), pr, 1 / cost, "Kalshi", f"buy YES at {ask * 100:.0f}¢ (+fee)",
                    label=f"{nm} to win")
    # total games — consensus line, blended half with the books' own over chance
    if mkt["totals"]:
        pts = [t[1] for t in mkt["totals"]]
        line = _wmedian(pts, [t[4] for t in mkt["totals"]])
        same = [t for t in mkt["totals"] if t[1] == line]
        dv = [_devig(t[2], t[3]) for t in same]
        dv = [x for x in dv if not np.isnan(x)]
        po, pu = _p_over(sim["total"], line)
        if dv:
            mo = float(np.median(dv))
            w_ = TEN_TOTAL_MODEL_W
            po, pu = w_ * po + (1 - w_) * mo * (po + pu), w_ * pu + (1 - w_) * (1 - mo) * (po + pu)
        bo_ = max(same, key=lambda t: _amer_to_dec(t[2]))
        bu_ = max(same, key=lambda t: _amer_to_dec(t[3]))
        add("TOTAL", "OVER", line, po, _amer_to_dec(bo_[2]), bo_[0], label=f"Over {line:g} games")
        add("TOTAL", "UNDER", line, pu, _amer_to_dec(bu_[3]), bu_[0], label=f"Under {line:g} games")
    # game spread
    if mkt["spreads"]:
        pts = [s[1] for s in mkt["spreads"]]
        line = _wmedian(pts, [s[4] for s in mkt["spreads"]])
        same = [s for s in mkt["spreads"] if s[1] == line]
        diff = sim["ga"] - sim["gb"]
        pa_ = float((diff + line > 0).mean())
        pb_ = float((diff + line < 0).mean())
        dv = [x for x in (_devig(s[2], s[3]) for s in same) if not np.isnan(x)]
        if dv:
            mo = float(np.median(dv))
            w_ = TEN_TOTAL_MODEL_W
            pa_, pb_ = w_ * pa_ + (1 - w_) * mo * (pa_ + pb_), w_ * pb_ + (1 - w_) * (1 - mo) * (pa_ + pb_)
        ba = max(same, key=lambda s: _amer_to_dec(s[2]))
        bb = max(same, key=lambda s: _amer_to_dec(s[3]))
        add("SPREAD", sA, line, pa_, _amer_to_dec(ba[2]), ba[0], label=f"{sA} {line:+g} games")
        add("SPREAD", sB, -line, pb_, _amer_to_dec(bb[3]), bb[0], label=f"{sB} {-line:+g} games")
    # aces / double faults: his rate × the tour's rate on this surface × what the opponent allows × height ×
    # how fast this tournament's courts play (its aces vs what its players usually hit — cut ATP ace misses
    # from 2.60 to 2.54 a match, WTA 1.63 → 1.62),
    # times the serve points he plays in each simulated match (negative binomial spread, measured)
    PR = TEN_PROPS.get(tour, TEN_PROPS["ATP"])
    base_ace, base_df = M.sv_base(info["surface"])
    rng_ = np.random.default_rng(23)
    props = {}
    for nm, me, op, tot_ in ((sA, A, B, sim["total_arr"]), (sB, B, A, sim["total_arr"])):
        v_, o_ = M.serve_view(me), M.serve_view(op)
        htz = ((v_["ht"] - PR["ht0"]) / 10) if v_["ht"] == v_["ht"] else 0.0
        ca_, cd_ = PR["ace"], PR["df"]
        r_ace = base_ace * math.exp(ca_["icpt"] + ca_["lp"] * math.log(np.clip(v_["ace"], 0.05, 10))
                                    + ca_["lo"] * math.log(np.clip(o_["aa"], 0.2, 5)) + ca_["htz"] * htz
                                    + ca_.get("lct", 0) * math.log(M.court_speed(info.get("city"))))
        r_df = base_df * math.exp(cd_["icpt"] + cd_["lp"] * math.log(np.clip(v_["df"], 0.05, 10)) + cd_["htz"] * htz)
        svpt = tot_ / 2.0 * PR["svpg"]
        out_ = {}
        for key_, rate, k_ in (("ACES", r_ace, ca_["k"]), ("DOUBLE_FAULTS", r_df, cd_["k"])):
            mu = np.maximum(rate * svpt, 0.05)
            out_[key_] = rng_.negative_binomial(k_, k_ / (k_ + mu))
        out_["n"] = v_["n"]
        props[nm] = out_
    # Underdog lines (and any line typed in): games won, aces, double faults
    for nm, arr, full in ((sA, sim["ga"], a), (sB, sim["gb"], b)):
        udp = (ud or {}).get(_ten_norm(full), {})
        if isinstance(udp, list):
            udp = {"GAMES_WON": udp}
        for stat_, data_, word in (("GAMES_WON", arr, "games won"), ("ACES", props[nm]["ACES"], "aces"),
                                   ("DOUBLE_FAULTS", props[nm]["DOUBLE_FAULTS"], "double faults")):
            typed = (lines or {}).get(nm, []) if stat_ == "GAMES_WON" else (lines or {}).get(f"{nm}|{stat_}", [])
            for L in udp.get(stat_, []) + typed:
                po, pu = _p_over(data_, L)
                thin = stat_ != "GAMES_WON" and props[nm]["n"] < 10
                note_ = "few matches with serve stats — less certain" if thin else ""
                add(stat_, "OVER", L, po, None, "Underdog", note=note_, key=nm, label=f"{nm} over {L:g} {word}", ud=True)
                add(stat_, "UNDER", L, pu, None, "Underdog", note=note_, key=nm, label=f"{nm} under {L:g} {word}", ud=True)
    if lines and lines.get("TOTAL"):
        for L in lines["TOTAL"]:
            po, pu = _p_over(sim["total"], L)
            add("TOTAL", "OVER", L, po, None, "your line", label=f"Over {L:g} games", ud=True)
            add("TOTAL", "UNDER", L, pu, None, "your line", label=f"Under {L:g} games", ud=True)
    # keep, per market+pick+line, only the best price
    best = {}
    for bt in bets:
        k = (bt["market"], bt["pick"], bt["line"] if bt["market"] != "ML" else 0, bt["label"])
        if k not in best or (bt["ev"] if not np.isnan(bt["ev"]) else -9) > (best[k]["ev"] if not np.isnan(best[k]["ev"]) else -9):
            best[k] = bt
    bets = sorted(best.values(), key=lambda x: (-x["ok"], -(x["ev"] if not np.isnan(x["ev"]) else x["prob"] - 1)))
    conf = min(inf["na"], inf["nb"])
    flags = []
    if conf < 10:
        flags.append(f"Thin record: {sA if inf['na'] < inf['nb'] else sB} has only {conf} tour-level matches on file")
    if A == a and " " in a and not a.endswith("."):
        flags.append(f"{sA} isn't in the tour-level results — rated from scratch")
    if B == b and " " in b and not b.endswith("."):
        flags.append(f"{sB} isn't in the tour-level results — rated from scratch")
    if info.get("alt", 0) >= 500:
        flags.append(f"Altitude {info['alt']} m — the ball flies: more holds and tiebreaks")
    return {"tour": tour, "a": sA, "b": sB, "A": A, "B": B, "p": float(p), "p_model": float(p_model),
            "p_market": float(fair_mkt) if not np.isnan(fair_mkt) else np.nan, "market_src": src, "info": info,
            "parts": parts, "sim": {k: v for k, v in sim.items() if k in ("exp_total", "exp_ga", "exp_gb", "need")},
            "props": {nm: {"aces": float(np.mean(v["ACES"])), "dfs": float(np.mean(v["DOUBLE_FAULTS"])), "n": v["n"]}
                      for nm, v in props.items()},
            "sets": set_probs, "bets": bets, "mkt": mkt, "flags": flags, "fair_a": _dec_to_amer(1 / max(p, 1e-6)),
            "fair_b": _dec_to_amer(1 / max(1 - p, 1e-6)), "when": str(when.date()), "start": start,
            "id": espn_id, "event": event, "round": rnd, "ca": ca, "cb": cb,
            "tb": (tb_a, tb_b), "n": (inf["na"], inf["nb"])}


def ten_underdog():
    """Underdog's tennis lines: {normalized player name: {"GAMES_WON" / "ACES" / "DOUBLE_FAULTS": [lines]}}"""
    try:
        data = None
        for url in ("https://api.underdogfantasy.com/beta/v6/over_under_lines",
                    "https://api.underdogfantasy.com/beta/v5/over_under_lines"):
            try:
                data = _get_json(url, ttl_hours=0.25)
                break
            except RuntimeError:
                continue
        if not data:
            raise RuntimeError("blocked")
        players = {p.get("id"): p for p in data.get("players", []) or []}
        apps = {x.get("id"): x for x in data.get("appearances", []) or []}
        ous = {o.get("id"): o for o in data.get("over_unders", []) or []}
        out = {}
        for ln in data.get("over_under_lines", []) or []:
            if ln.get("status") not in (None, "active"):
                continue
            ou = ln.get("over_under") or ous.get(ln.get("over_under_id")) or {}
            ast = ou.get("appearance_stat") or {}
            pl = players.get((apps.get(ast.get("appearance_id")) or {}).get("player_id")) or {}
            if "TENNIS" not in str(pl.get("sport_id") or "").upper():
                continue
            stat = str(ast.get("stat") or "").lower()
            if stat not in TEN_UD_STATS:
                continue
            nm = _ten_norm(f"{pl.get('first_name', '')} {pl.get('last_name', '')}")
            v = _num(ln.get("stat_value"))
            if not np.isnan(v):
                out.setdefault(nm, {}).setdefault(TEN_UD_STATS[stat], []).append(v)
        _ten_note("underdog", True, f"{sum(len(x) for v in out.values() for x in v.values())} tennis lines "
                  "(games won, aces, double faults)")
        return out
    except Exception as err:  # noqa: BLE001
        _ten_note("underdog", False, f"board not readable from here ({str(err)[:40]})")
        return {}


def ten_board(date=None, tours=TEN_TOURS, progress=None):
    """Every singles match on the day, each with the full card, best bets first."""
    day = _day(date)
    cards, errs = [], []
    ud = ten_underdog()
    for ti, tour in enumerate(tours):
        try:
            if progress:
                progress(0.02 + 0.45 * ti / len(tours), f"Loading {tour}…")
            ten_build(tour, progress=progress)
        except Exception as err:  # noqa: BLE001
            errs.append(f"{tour}: {err}")
            continue
        try:
            ms = [m for m in ten_espn_day(tour, day) + ten_espn_day(tour, day + pd.Timedelta(days=1))
                  if _ten_et_day(m["start"]) == day]
            _ten_note(f"espn {tour}", True, f"{len(ms)} matches on {day.date()}")
        except Exception as err:  # noqa: BLE001
            errs.append(f"{tour} schedule: {err}")
            ms = []
        seen = set()
        ms = [m for m in ms if not (m["id"] in seen or seen.add(m["id"]))]
        kal = ten_kalshi(tour)
        # Challengers, WTA 125 and ITF: ESPN doesn't list them, Kalshi does
        names_ = _ten_names(_TEN[tour])
        have = {frozenset((names_.find(m["a"]), names_.find(m["b"]))) for m in ms}
        n_minor = 0
        for ka, kb, kp in kal:
            if _ten_et_day(kp["time"]) != day:
                continue
            a_, b_ = names_.find(kp["a"]), names_.find(kp["b"])
            if frozenset((a_, b_)) in have:
                continue
            if kp["level"] == "ITF" and not (_TEN[tour]["model"].known(a_) or _TEN[tour]["model"].known(b_)):
                continue                       # an ITF match from the other tour
            have.add(frozenset((a_, b_)))
            n_minor += 1
            ms.append({"id": kp["ticker"], "a": kp["a"], "b": kp["b"], "ca": "", "cb": "", "start": kp["time"],
                       "event": kp["event"] or kp["level"], "major": False, "round": kp["round"],
                       "venue": _ten_city(kp["event"]), "court": "", "state": "pre", "status": "",
                       "completed": False, "level": None if kp["level"] in ("ATP", "WTA") else kp["level"]})
        if n_minor:
            _ten_note(f"kalshi {tour}", True, f"{n_minor} Challenger / 125 / ITF / other matches on {day.date()}")
        books = ten_book_odds(tour) if ms else []
        for i, m in enumerate(ms):
            if progress and i % 5 == 0:
                progress(0.5 + 0.45 * (ti + i / max(len(ms), 1)) / len(tours), f"{tour}: match {i + 1} of {len(ms)}")
            try:
                c = ten_predict(tour, m["a"], m["b"], when=day, venue=m["venue"], event=m["event"], major=m["major"],
                                ca=m["ca"], cb=m["cb"], rnd=m["round"], books=books, kalshi=kal, ud=ud,
                                espn_id=m["id"], start=m["start"], level=m.get("level"))
                c["state"], c["status"], c["completed"] = m["state"], m["status"], m["completed"]
                c["court"] = m["court"]
                cards.append(c)
            except Exception as err:  # noqa: BLE001
                errs.append(f"{m['a']} vs {m['b']}: {str(err)[:60]}")
    cards.sort(key=lambda c: (-max([bt["ev"] for bt in c["bets"] if bt["ok"] and not np.isnan(bt["ev"])] or
                                   [0.0 if any(bt["ok"] for bt in c["bets"]) else -1.0]),
                              -abs(c["p"] - 0.5)))
    return {"date": str(day.date()), "cards": cards, "errors": errs}


# ---------------------------------------------------------------- saving + grading
def ten_bet_key(c, bt):
    return f"{c['tour']}|{c['a']} vs {c['b']}|{bt['label']}"


def ten_save(c, bt, source="me"):
    """Save a tennis bet in picks.csv like any other game pick (graded automatically)."""
    if bt["market"] == "ML":
        line, pick = bt["amer"], bt["pick"]
    elif bt["market"] == "SPREAD":
        line, pick = bt["line"], bt["pick"]
    else:
        line, pick = bt["line"], bt["pick"]
    team = bt.get("who") if bt["market"] == "GAMES_WON" and bt.get("who") else c["a"]
    pid, new = _add_pick({
        "kind": "team", "source": source, "sport": c["tour"], "player": f"{c['a']} vs {c['b']}",
        "stat": bt["market"], "line": line, "pick": pick, "mult": 1, "prob": round(bt["prob"], 4),
        "raw_prob": round(bt["prob"], 4), "projection": round(c["p"], 4),
        "agree": sum(1 for x in c["parts"] if x[0] == (pick if bt["market"] in ("ML", "SPREAD") else c["a"])),
        "factors": f"where={bt['where']};mkt={c['market_src']}", "team": team,
        "opponent": c["b"] if team == c["a"] else c["a"], "game_date": c["when"], "game_id": c.get("id") or "",
        "mv": MODEL_GEN})
    return (f"✅ Saved #{pid}: " if new else f"Already saved #{pid}: ") + f"{bt['label']} ({c['a']} vs {c['b']})"


def ten_grade(r):
    """(actual, result) for a saved tennis bet, from ESPN's final score. Retirements/walkovers → VOID
    (most books void a match bet that isn't finished; Kalshi pays the player who advances)."""
    gday = pd.Timestamp(r["game_date"])
    found = None
    for d in (gday, gday + pd.Timedelta(days=1), gday - pd.Timedelta(days=1), gday + pd.Timedelta(days=2)):
        for m in ten_espn_day(str(r["sport"]), d):
            if (r.get("game_id") and m["id"] == str(r["game_id"])) or \
                    ({_ten_norm(m["a"]), _ten_norm(m["b"])} == {_ten_norm(x) for x in str(r["player"]).split(" vs ")}):
                found = m
                break
        if found:
            break
    if not found or not found["completed"] or found["winner"] < 0:
        return None, None
    m = found
    if m["walkover"] or m["retired"]:
        return 0, "VOID"
    ga = sum(int(x) for x in m["sets_a"] if not np.isnan(x))
    gb = sum(int(x) for x in m["sets_b"] if not np.isnan(x))
    na, nb = _ten_norm(m["a"]), _ten_norm(m["b"])
    stat, pick, line = r["stat"], str(r["pick"]), _num(r["line"])
    picked_a = _ten_norm(pick) == na or (_ten_norm(pick) != nb and _ten_norm(r.get("team")) == na)
    if stat == "ML":
        won = (m["winner"] == 0) == (_ten_norm(pick) == na)
        return (1 if won else -1), ("WIN" if won else "LOSS")
    if stat == "SPREAD":
        diff = (ga - gb) if _ten_norm(pick) == na else (gb - ga)
        v = diff + line
        return diff, "PUSH" if v == 0 else "WIN" if v > 0 else "LOSS"
    if stat == "TOTAL":
        return ga + gb, _grade(pick, line, ga + gb)
    if stat == "GAMES_WON":
        who = _ten_norm(r.get("team"))
        x = ga if who == na else gb if who == nb else (ga if picked_a else gb)
        return x, _grade(pick, line, x)
    return None, None


# ---------------------------------------------------------------- screens
def _ten_time(c):
    try:
        t = pd.Timestamp(c.get("start")).tz_convert("America/Chicago")
        return t.strftime("%-I:%M %p CT")
    except Exception:  # noqa: BLE001
        return ""


def _ten_short(name):
    t = str(name).split()
    return " ".join(t[1:]) if len(t) > 1 else str(name)


def _ten_flag(country):
    return f" ({_e(country)})" if country else ""


def ten_render_card(c, open_=True):
    """One match as a card: win bar, the verdict, every bet with its price and return, why."""
    if not c:
        return ""
    a, b, p, info = c["a"], c["b"], c["p"], c["info"]
    sub = " · ".join(x for x in (c["tour"], c.get("event") or "", c.get("round") or "",
                                 f"{info['surface']} {'indoors' if info['indoor'] else 'outdoors'}",
                                 f"best of {info['bo']}", _ten_time(c), c.get("status") or "") if x)
    bar = (f'<div style="margin-top:10px;display:flex;height:26px;border-radius:13px;overflow:hidden;font-size:12px;'
           f'font-weight:700;color:#fff"><div style="width:{p * 100:.0f}%;background:var(--se-accent);display:flex;'
           f'align-items:center;padding-left:8px;white-space:nowrap">{_e(_ten_short(a))} {p:.0%}</div>'
           f'<div style="width:{(1 - p) * 100:.0f}%;background:#6b7280;display:flex;align-items:center;'
           f'justify-content:flex-end;padding-right:8px;white-space:nowrap">{_e(_ten_short(b))} {1 - p:.0%}</div></div>')
    mk = c["p_market"]
    tiles = ('<div class="row" style="margin-top:8px">'
             + _tile("Model alone", f"{_ten_short(a)} {c['p_model']:.0%}")
             + _tile(f"Market ({c['market_src']})", f"{mk:.0%}" if mk == mk else "—")
             + _tile(f"Fair odds {_ten_short(a)}", _fmt_amer(c["fair_a"]))
             + _tile(f"Fair odds {_ten_short(b)}", _fmt_amer(c["fair_b"])) + "</div>")
    ok = [bt for bt in c["bets"] if bt["ok"]]
    if ok:
        bt = ok[0]
        extra = (f" · {bt['where']} {_fmt_amer(bt['amer'])} · returns {bt['ev']:+.0%} per bet on average"
                 if not bt["ud"] else f" · {bt['where']} pick'em")
        verdict = (f'<div class="verdict v-lean"><div class="big">{_e(bt["label"])}</div>'
                   f'<div>{bt["prob"]:.0%} to hit{_e(extra)}</div></div>')
    else:
        fav, fo = (a, c["fair_a"]) if p >= 0.5 else (b, c["fair_b"])
        verdict = (f'<div class="verdict v-pass"><div class="big">Pass</div><div>No price here beats the fair odds. '
                   f'{_e(fav)} is only worth it at {_fmt_amer(fo)} or better.</div></div>')
    rows = ""
    for bt in c["bets"]:
        price = "pick'em" if bt["ud"] else f"{_fmt_amer(bt['amer'])} {_e(bt['where'])}"
        ev = "—" if bt["ud"] or bt["ev"] != bt["ev"] else f'{bt["ev"]:+.0%}'
        rows += (f'<tr><td><b>{_e(bt["label"])}</b> {"✅" if bt["ok"] else ""}<div class="sub">{_e(bt["note"])}</div></td>'
                 f'<td class="{"good" if bt["ok"] else ""}">{bt["prob"]:.0%}</td><td>{price}</td><td>{ev}</td></tr>')
    bets = ('<table><tr><th>Bet</th><th>Chance</th><th>Best price</th><th>Avg return</th></tr>' + rows + "</table>"
            if rows else '<div class="sub">No odds posted for this match yet — use the fair odds above: if your '
                         'book pays more than them, that side is worth a bet.</div>')
    why = ""
    for side in (a, b):
        items = [x for x in c["parts"] if x[0] == side]
        if items:
            why += (f'<div style="margin-top:6px"><b class="acc">Points to {_e(side)}</b><ul class="why">'
                    + "".join(f"<li>{_e(t)} <span class='sub'>({pp:+.1%})</span></li>" for _, t, pp, _k in items)
                    + "</ul></div>")
    if not why:
        why = '<div class="sub">The two players rate about even on every factor.</div>'
    if c["market_src"] != "model only":
        why += ('<div class="sub" style="margin-top:4px">With a market price posted, the final chance leans on it '
                '(it has beaten the model on past seasons) — the factors above explain the model-alone number.</div>')
    s = c["sim"]
    sets = sorted(c["sets"].items(), key=lambda x: -x[1])[:6]
    pr_ = c.get("props") or {}
    aces_ = ""
    if pr_:
        aces_ = ('<div class="row" style="margin-top:6px">' + "".join(
            _tile(f"{_ten_short(nm)} aces / DFs", f"{v['aces']:.1f} / {v['dfs']:.1f}") for nm, v in pr_.items()) + "</div>")
        if any(v["n"] < 10 for v in pr_.values()):
            aces_ += '<div class="sub">Few matches with serve stats for one player — aces/DFs less certain.</div>'
    games = (f'<div class="row">' + _tile("Total games", f"{s['exp_total']:.1f}")
             + _tile(f"{_ten_short(a)} games", f"{s['exp_ga']:.1f}") + _tile(f"{_ten_short(b)} games", f"{s['exp_gb']:.1f}")
             + "</div><table><tr><th>Set score</th><th>Chance</th></tr>"
             + "".join(f"<tr><td>{_e(k)}</td><td>{v:.0%}</td></tr>" for k, v in sets) + "</table>" + aces_)
    books = c["mkt"].get("books") or []
    kal = c["mkt"].get("kalshi")
    blist = "".join(f"<tr><td>{_e(nm)}</td><td>{_fmt_amer(x)}</td><td>{_fmt_amer(y)}</td></tr>" for nm, x, y in books)
    if kal:
        blist += (f"<tr><td>Kalshi (YES ask)</td><td>{kal['a']['ask'] * 100:.0f}¢</td>"
                  f"<td>{kal['b']['ask'] * 100:.0f}¢</td></tr>")
    blist = (f'<details><summary>Every price</summary><table><tr><th>Book</th><th>{_e(a)}</th><th>{_e(b)}</th></tr>'
             f'{blist}</table></details>') if blist else ""
    flags = "".join(f'<div class="banner amber">{_e(f)}</div>' for f in c["flags"])
    body = (f'<div class="card"><h3>{_e(a)}{_ten_flag(c.get("ca"))} vs {_e(b)}{_ten_flag(c.get("cb"))}</h3>'
            f'<div class="sub">{_e(sub)}</div>{bar}{tiles}{verdict}{flags}'
            f'<h4 style="margin-top:10px">Bets</h4>{bets}{blist}'
            f'<details{" open" if open_ else ""}><summary>Why</summary>{why}</details>'
            f'<details><summary>Games, sets, aces &amp; double faults</summary>{games}</details></div>')
    return body


def ten_render_board(bd, only_bets=False):
    cards = bd.get("cards") or []
    errs = bd.get("errors") or []
    head = ""
    if errs:
        head += '<div class="banner amber">' + _e(" · ".join(errs[:4])) + "</div>"
    if not cards:
        return (f'<div class="se">{head}<div class="card">No singles matches found for {_e(bd.get("date"))}. '
                'Pythia looks at ESPN (ATP/WTA tour) and Kalshi (Challengers, WTA 125, ITF) — if both came back '
                'empty, open <b>How it\'s doing + data check</b> to see which one failed. You can still test any '
                'matchup with <b>One match</b> below.</div></div>')
    good = [c for c in cards if any(bt["ok"] for bt in c["bets"])]
    rest = [c for c in cards if c not in good]
    n_b = sum(1 for c in good for bt in c["bets"] if bt["ok"])
    head += (f'<div class="banner blue">{len(cards)} matches on {_e(bd["date"])} · {n_b} bet'
             f'{"s" if n_b != 1 else ""} clear the bar (≥{TEN_MIN_EV:.0%} average return at the best price, '
             f'≥{TEN_MIN_PROB:.0%} to win; Underdog games-won picks need {BREAK_EVEN.get("2-pick power", .577):.1%}).</div>')
    out = head
    if good:
        out += '<div class="section">✅ Bets that clear the bar</div>' + "".join(ten_render_card(c, False) for c in good)
    if rest and not only_bets:
        out += '<div class="section">Every other match</div><div class="sub">Tap one for the full card.</div>'
        for c in rest:
            fav = c["a"] if c["p"] >= .5 else c["b"]
            pf = max(c["p"], 1 - c["p"])
            mk = c["p_market"]
            mtxt = "" if mk != mk else f" · market {(mk if c['p'] >= .5 else 1 - mk):.0%}"
            out += (f'<details class="card" style="padding:10px 14px"><summary>{_e(c["a"])} vs {_e(c["b"])}'
                    f'<div class="sub" style="font-weight:400">{_e(_ten_time(c))} · {_e(c["info"]["surface"])} · '
                    f'<b>{_e(_ten_short(fav))} {pf:.0%}</b> · fair {_fmt_amer(c["fair_a"] if c["p"] >= .5 else c["fair_b"])}'
                    f'{_e(mtxt)}</div></summary>{ten_render_card(c, True)}</details>')
    return f'<div class="se">{out}</div>'


_TEN_FACTOR_NAMES = {
    "x": "Surface + overall rating gap", "pts": "Ranking points", "x_bo5": "Best of 5 (extra for the better player)",
    "x_low": "Small 250-level event (more upsets)", "x_preslam": "Week before a Slam (favorites coast)",
    "fat3": "Games played the last 3 days (per 10)", "fat14": "Games played 4–14 days ago (per 30)",
    "rust": "Time off (per 2 months past 3 weeks)", "hurt": "Retired / withdrew recently",
    "form": "Beating expectations lately", "indoor": "Indoor specialist", "travel": "Changed continents (jet lag)",
    "h2h": "Head-to-head beyond ratings", "new": "Thin record (under 10 matches)"}


def ten_render_status():
    """Data check + the honest backtest for each tour."""
    out = '<div class="se"><div class="card"><h4>Tennis data</h4><ul class="why">'
    for k, (ok, note) in sorted(_TEN_STATUS.items()):
        out += f'<li>{"✅" if ok else "⚠️"} <b>{_e(k)}</b> — {_e(note)}</li>'
    if not _TEN_STATUS:
        out += "<li>Nothing loaded yet — press Find tennis picks or Rebuild.</li>"
    out += "</ul></div>"
    for tour in TEN_TOURS:
        b = _TEN.get(tour)
        if not b:
            continue
        st = b["stats"]
        out += f'<div class="card"><h4>{tour} — how it did on the last 12 months it never saw</h4>'
        if st.get("test_n"):
            out += ('<div class="row">' + _tile("Matches graded", f"{st['test_n']:,}")
                    + _tile("Model picked the winner", f"{st['acc_model']:.1%}")
                    + (_tile("Same matches: model vs betting favorite",
                             f"{st['acc_model_mk']:.1%} vs {st['acc_mkt']:.1%}") if st.get("n_mk") else "")
                    + (_tile("Challenger / 125 / ITF", f"{st['acc_minor']:.1%} of {st['n_minor']:,}")
                       if st.get("n_minor") else "")
                    + "</div>")
            rb, nb = st.get("roi_best"), st.get("bets_best", 0)
            ra, na = st.get("roi_avg"), st.get("bets_avg", 0)
            out += (f'<div class="sub" style="margin-top:6px">Log loss (lower = sharper): model alone '
                    f'{st["ll_model_mk"]:.3f}, market {st["ll_mkt"]:.3f}, final blend {st["ll_blend"]:.3f}. '
                    f'Bets the app would have made: at the best price anywhere {nb} bets, '
                    f'{(rb if rb == rb else 0):+.1%} per bet; at the average price {na} bets'
                    + (f", {ra:+.1%} per bet" if na else "") + ".</div>")
        bl = b["blend"]
        out += (f'<div class="sub" style="margin-top:6px">Final chance when a market exists = market × {bl["lm"]:.2f}'
                f' + model × {bl["z"]:.2f} (in log-odds; learned from {st["n_fit"]:,} matches). '
                + ("A market weight above 1 means favorites win a bit MORE often than their odds say "
                   "(the favorite–longshot bias) — Pythia leans into that. " if bl["lm"] > 1.02 else "")
                + ("The model added nothing on top of the market in these seasons, so priced matches follow the "
                   "market and bets come from price gaps between books/Kalshi. " if bl["z"] < 0.02 else "")
                + "</div>")
        out += '<details><summary>Learned factor weights</summary><table><tr><th>Factor</th><th>Weight</th></tr>'
        for k, v in sorted(b["coef"].items(), key=lambda x: -abs(x[1])):
            out += f"<tr><td>{_e(_TEN_FACTOR_NAMES.get(k, k))}</td><td>{v:+.3f}</td></tr>"
        out += "</table></details></div>"
    return out + "</div>"


# ====================================================================== SOCCER =====
# Who wins (or a draw), total goals and both-teams-to-score for the big five European leagues.
#   * History: every match of the last seasons with shots + shots on target (football-data.co.uk's
#     numbers, mirrored free on GitHub by datasets/football-datasets — no download from their site).
#   * This season: ESPN's scoreboards (results, and the schedule of upcoming games).
#   * Prices: The Odds API (your key) — ~10 books incl. Pinnacle, match result + total goals + BTTS.
# Model: each team gets an attack and a defense number from a weighted Poisson fit (recent games
# count more, half-life SOC_HALF_LIFE days) on a mix of real goals and a shots-based expected-goals
# number (shots on target ≈ 0.33 goals). Dixon-Coles fixes the 0-0 / 1-1 draw rate.
# Tested on every 2024-25 and 2025-26 league game, refitting week by week on earlier games only:
#   result (home/draw/away) log loss 0.989 vs 1.075 for a home/draw/away base rate, favorite right 52%;
#   mixing in shots beat goals alone (0.997); total goals 0.682 vs 0.691; BTTS barely beats a base rate.
# The betting market on these leagues is sharper than that, so with odds posted the final chance is
# mostly the market (SOC_MODEL_W) and bets come from a price beating the no-vig consensus.
SOC_LEAGUES = {
    "EPL": ("premier-league", "eng.1", "soccer_epl", "Premier League"),
    "LALIGA": ("la-liga", "esp.1", "soccer_spain_la_liga", "La Liga"),
    "BUNDESLIGA": ("bundesliga", "ger.1", "soccer_germany_bundesliga", "Bundesliga"),
    "SERIEA": ("serie-a", "ita.1", "soccer_italy_serie_a", "Serie A"),
    "LIGUE1": ("ligue-1", "fra.1", "soccer_france_ligue_one", "Ligue 1")}
SOC_HIST_URL = "https://raw.githubusercontent.com/datasets/football-datasets/main/datasets/{lg}/season-{s}.csv"
SOC_HALF_LIFE = 240         # days: a game this old counts half
SOC_GOAL_W = 0.4            # share of real goals in the fitted number (rest = shots-based expected goals)
SOC_XG = (0.329, 0.0)       # goals per shot on target / per off-target shot (fit on 2015-23)
SOC_RHO = -0.08             # Dixon-Coles low-score correction
SOC_MODEL_W = 0.25          # model's share next to the no-vig market price (log-odds)
SOC_MIN_EV = 0.03
SOC_MIN_PROB = 0.25
SOC_BOOKS = "pinnacle,betonlineag,lowvig,draftkings,fanduel,williamhill_us,betmgm,betrivers,bovada,novig"
_SOC = {}
_SOC_LOCK = threading.Lock()
_SOC_STATUS = {}
_SOC_ALIAS = {"man city": "manchester city", "man united": "manchester united", "nottm forest": "nottingham forest",
              "wolves": "wolverhampton wanderers", "spurs": "tottenham hotspur", "tottenham": "tottenham hotspur",
              "ath bilbao": "athletic club", "ath madrid": "atletico madrid", "betis": "real betis",
              "sociedad": "real sociedad", "celta": "celta vigo", "espanol": "espanyol", "vallecano": "rayo vallecano",
              "alaves": "deportivo alaves", "ein frankfurt": "eintracht frankfurt", "fc koln": "fc cologne",
              "mgladbach": "borussia monchengladbach", "dortmund": "borussia dortmund", "leverkusen": "bayer leverkusen",
              "mainz": "mainz 05", "paris sg": "paris saint germain", "inter": "internazionale", "milan": "ac milan",
              "verona": "hellas verona", "st pauli": "st pauli", "hamburg": "hamburg sv", "newcastle": "newcastle united",
              "west ham": "west ham united", "leeds": "leeds united", "brighton": "brighton hove albion",
              "bournemouth": "afc bournemouth", "sheffield united": "sheffield united", "sheffield utd": "sheffield united",
              "luton": "luton town", "ipswich": "ipswich town", "leicester": "leicester city", "st etienne": "saint etienne",
              "werder bremen": "werder bremen", "union berlin": "union berlin", "hoffenheim": "tsg hoffenheim",
              "stuttgart": "vfb stuttgart", "wolfsburg": "vfl wolfsburg", "augsburg": "fc augsburg",
              "freiburg": "sc freiburg", "bochum": "vfl bochum", "lens": "rc lens", "lyon": "olympique lyonnais",
              "marseille": "olympique marseille", "nice": "ogc nice", "brest": "stade brestois", "rennes": "stade rennais",
              "le havre": "le havre ac", "monaco": "as monaco", "roma": "as roma", "napoli": "napoli"}


def _soc_note(k, ok, note=""):
    _SOC_STATUS[k] = (bool(ok), str(note)[:140])


def _soc_key(name):
    import re
    n = _ten_norm(name)
    n = _SOC_ALIAS.get(n, n)
    n = re.sub(r"\b(fc|cf|afc|ac|as|ssc|sc|ss|us|ogc|rc|club|calcio|cfc|1|fsv|vfl|vfb|tsg|sv|bv|hsc|rcd|ud|cd|"
               r"de|ca|real|stade|olympique|the)\b", " ", n)
    return " ".join(n.split())


def _soc_match_names(hist_names, espn_names):
    """{history name: ESPN name} for teams that are in both (ESPN's names win in the app)."""
    import difflib
    out = {}
    ek = {e: _soc_key(e) for e in espn_names}
    for h in hist_names:
        hk = _soc_key(h)
        best, score = None, 0.0
        for e, k in ek.items():
            if not k or not hk:
                continue
            if hk == k:
                best, score = e, 1.0
                break
            s_ = difflib.SequenceMatcher(None, hk, k).ratio()
            if set(hk.split()) <= set(k.split()) or set(k.split()) <= set(hk.split()):
                s_ = max(s_, 0.9)
            if s_ > score:
                best, score = e, s_
        if best and score >= 0.75:
            out[h] = best
    return out


def _soc_season_codes():
    d = _day()
    y = d.year if d.month >= 7 else d.year - 1          # season starting year
    return [f"{str(x)[2:]}{str(x + 1)[2:]}" for x in (y - 2, y - 1, y)], y


def soc_history(lg):
    """Last two-plus seasons with shots, from the GitHub mirror."""
    import io
    slug = SOC_LEAGUES[lg][0]
    codes, _ = _soc_season_codes()
    fr = []
    for c in codes:
        try:
            blob = _ten_fetch(SOC_HIST_URL.format(lg=slug, s=c), ttl_hours=24 if c == codes[-1] else None)
            d = pd.read_csv(io.BytesIO(blob))
            fr.append(d)
        except FileNotFoundError:
            continue
        except Exception as err:  # noqa: BLE001
            _soc_note(f"history {lg}", False, f"{c}: {str(err)[:60]}")
    if not fr:
        return pd.DataFrame()
    d = pd.concat(fr, ignore_index=True)
    out = pd.DataFrame({"date": pd.to_datetime(d["Date"], errors="coerce", dayfirst=False),
                        "home": d["HomeTeam"].astype(str), "away": d["AwayTeam"].astype(str),
                        "hg": pd.to_numeric(d["FTHG"], errors="coerce"), "ag": pd.to_numeric(d["FTAG"], errors="coerce"),
                        "hs": pd.to_numeric(d.get("HS"), errors="coerce"), "as": pd.to_numeric(d.get("AS"), errors="coerce"),
                        "hst": pd.to_numeric(d.get("HST"), errors="coerce"), "ast": pd.to_numeric(d.get("AST"), errors="coerce"),
                        "src": "hist"})
    return out.dropna(subset=["date", "hg", "ag"])


def soc_espn(lg, start, end):
    """ESPN matches between two dates (one call): played ones with score (+ shots when ESPN has them)
    and upcoming ones."""
    code = SOC_LEAGUES[lg][1]
    old = pd.Timestamp(end) < _day() - pd.Timedelta(days=2)
    data = _get_json(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard",
                     {"dates": f"{pd.Timestamp(start):%Y%m%d}-{pd.Timestamp(end):%Y%m%d}", "limit": 1000},
                     ttl_hours=None if old else 0.25)
    out = []
    for ev in (data or {}).get("events", []) or []:
        for c in ev.get("competitions", []) or []:
            comps = c.get("competitors", []) or []
            if len(comps) != 2:
                continue
            h = next((x for x in comps if x.get("homeAway") == "home"), comps[0])
            a = next((x for x in comps if x.get("homeAway") == "away"), comps[1])
            st = (c.get("status") or ev.get("status") or {}).get("type") or {}

            def stat(x, *keys):
                for s_ in x.get("statistics", []) or []:
                    if str(s_.get("name", "")).lower() in keys:
                        return _num(s_.get("displayValue") or s_.get("value"))
                return np.nan
            out.append({"id": str(ev.get("id") or c.get("id")), "date": ev.get("date") or c.get("date"),
                        "home": (h.get("team") or {}).get("displayName") or "", "away": (a.get("team") or {}).get("displayName") or "",
                        "hg": _num(h.get("score")), "ag": _num(a.get("score")), "completed": bool(st.get("completed")),
                        "state": st.get("state") or "", "status": st.get("description") or st.get("detail") or "",
                        "hs": stat(h, "totalshots", "shots"), "as": stat(a, "totalshots", "shots"),
                        "hst": stat(h, "shotsontarget"), "ast": stat(a, "shotsontarget"),
                        "venue": ((c.get("venue") or {}).get("fullName")) or ""})
    return out


def _soc_fit(df, when):
    """Attack / defense per team + home edge (weighted Poisson)."""
    from sklearn.linear_model import PoissonRegressor
    tr = df[(df["date"] < when) & (df["date"] >= when - pd.Timedelta(days=730))]
    teams = sorted(set(tr["home"]) | set(tr["away"]))
    ix = {t: i for i, t in enumerate(teams)}
    n = len(teams)
    age = (when - tr["date"]).dt.days.to_numpy()
    w = 0.5 ** (age / SOC_HALF_LIFE)
    xh = (SOC_XG[0] * tr["hst"] + SOC_XG[1] * (tr["hs"] - tr["hst"])).clip(lower=0).fillna(tr["hg"]).to_numpy()
    xa = (SOC_XG[0] * tr["ast"] + SOC_XG[1] * (tr["as"] - tr["ast"])).clip(lower=0).fillna(tr["ag"]).to_numpy()
    X = np.zeros((2 * len(tr), 2 * n + 1))
    y = np.zeros(2 * len(tr))
    sw = np.r_[w, w]
    for k, (h, a) in enumerate(zip(tr["home"], tr["away"])):
        X[k, ix[h]] = 1
        X[k, n + ix[a]] = 1
        X[k, 2 * n] = 1
        X[len(tr) + k, ix[a]] = 1
        X[len(tr) + k, n + ix[h]] = 1
    y[:len(tr)] = SOC_GOAL_W * tr["hg"].to_numpy() + (1 - SOC_GOAL_W) * xh
    y[len(tr):] = SOC_GOAL_W * tr["ag"].to_numpy() + (1 - SOC_GOAL_W) * xa
    pr = PoissonRegressor(alpha=1e-3, max_iter=400).fit(X, y, sample_weight=sw)
    c = pr.coef_
    att = {t: float(c[ix[t]]) for t in teams}
    dfn = {t: float(c[n + ix[t]]) for t in teams}
    games = {t: int(((tr["home"] == t) | (tr["away"] == t)).sum()) for t in teams}
    return {"b": float(pr.intercept_), "home": float(c[2 * n]), "att": att, "def": dfn, "games": games,
            "n": len(tr), "newest": str(tr["date"].max().date()) if len(tr) else ""}


def _soc_grid(lh, la, rho=SOC_RHO, mx=10):
    from scipy.stats import poisson
    i = np.arange(mx + 1)
    M = np.outer(poisson.pmf(i, lh), poisson.pmf(i, la))
    M[0, 0] *= 1 - lh * la * rho
    M[0, 1] *= 1 + lh * rho
    M[1, 0] *= 1 + la * rho
    M[1, 1] *= 1 - rho
    return M / M.sum()


def soc_build(lg, progress=None, force=False):
    """History + this season from ESPN, team ratings. Rebuilt every 3 hours."""
    with _SOC_LOCK:
        b = _SOC.get(lg)
        if b and not force and time.time() - b["t"] < 3 * 3600:
            return b
        hist = soc_history(lg)
        _, y0 = _soc_season_codes()
        start = pd.Timestamp(year=y0, month=7, day=15)
        cur = []
        try:
            cur = soc_espn(lg, max(start, hist["date"].max() + pd.Timedelta(days=1)) if len(hist) else start, _day())
        except Exception as err:  # noqa: BLE001
            _soc_note(f"espn {lg}", False, str(err)[:80])
        played = [m for m in cur if m["completed"] and not np.isnan(m["hg"])]
        espn_names = {m["home"] for m in cur} | {m["away"] for m in cur}
        if len(hist):
            mp = _soc_match_names(set(hist["home"]) | set(hist["away"]), espn_names)
            hist = hist.assign(home=hist["home"].map(lambda x: mp.get(x, x)), away=hist["away"].map(lambda x: mp.get(x, x)))
        rows = [hist] if len(hist) else []
        if played:
            e = pd.DataFrame(played)
            e["date"] = e["date"].map(lambda x: _ten_et_day(x))
            rows.append(e[["date", "home", "away", "hg", "ag", "hs", "as", "hst", "ast"]].assign(src="espn"))
        if not rows:
            raise RuntimeError(f"Couldn't load any {SOC_LEAGUES[lg][3]} results.")
        df = pd.concat(rows, ignore_index=True).sort_values("date").reset_index(drop=True)
        fit = _soc_fit(df, _day() + pd.Timedelta(days=1))
        # promoted teams with no top-flight games: start them like a typical newly promoted side
        att_v, def_v = np.array(list(fit["att"].values())), np.array(list(fit["def"].values()))
        for t in espn_names:
            if t not in fit["att"]:
                fit["att"][t] = float(np.percentile(att_v, 15))
                fit["def"][t] = float(np.percentile(def_v, 85))
                fit["games"][t] = 0
        _soc_note(f"data {lg}", True, f"{len(df):,} games (history to {hist['date'].max().date() if len(hist) else '—'}, "
                  f"{len(played)} this season from ESPN)")
        b = {"t": time.time(), "fit": fit, "df": df, "upcoming": [m for m in cur if not m["completed"]]}
        _SOC[lg] = b
        return b


def soc_book_odds(lg):
    if not odds_key():
        _soc_note("odds", False, "no Odds API key — sportsbook check off")
        return []
    try:
        data = _odds_get(f"/sports/{SOC_LEAGUES[lg][2]}/odds", {"bookmakers": SOC_BOOKS, "markets": "h2h,totals",
                                                                 "oddsFormat": "american"}, ttl_hours=1)
        _soc_note("odds", True, f"{len(data or [])} {lg} games priced")
        return data or []
    except Exception as err:  # noqa: BLE001
        _soc_note("odds", False, str(err)[:80])
        return []


def soc_predict(lg, home, away, when=None, books=None, espn_id="", start=None, status=""):
    b = soc_build(lg)
    f = b["fit"]
    names = {k: k for k in f["att"]}
    keyed = {_soc_key(k): k for k in f["att"]}
    H = names.get(home) or keyed.get(_soc_key(home)) or home
    A = names.get(away) or keyed.get(_soc_key(away)) or away
    for t in (H, A):
        if t not in f["att"]:
            f["att"][t] = float(np.percentile(list(f["att"].values()), 15))
            f["def"][t] = float(np.percentile(list(f["def"].values()), 85))
            f["games"][t] = 0
    lh = math.exp(f["b"] + f["att"][H] + f["def"][A] + f["home"])
    la = math.exp(f["b"] + f["att"][A] + f["def"][H])
    M = _soc_grid(lh, la)
    ph, pdr, pa = float(np.tril(M, -1).sum()), float(np.trace(M)), float(np.triu(M, 1).sum())
    tot = np.add.outer(np.arange(M.shape[0]), np.arange(M.shape[1]))
    btts = float(M[1:, 1:].sum())
    model = {"H": ph, "D": pdr, "A": pa}
    # market: no-vig consensus (sharp books count more)
    mk = {"H": [], "D": [], "A": []}
    wts = []
    best = {}
    totals = []
    for ev in books or []:
        if {_soc_key(ev.get("home_team")), _soc_key(ev.get("away_team"))} != {_soc_key(home), _soc_key(away)}:
            continue
        for bk in ev.get("bookmakers", []) or []:
            title = bk.get("title") or bk.get("key")
            for m in bk.get("markets", []) or []:
                oc = m.get("outcomes", []) or []
                if m.get("key") == "h2h" and len(oc) == 3:
                    pr = {}
                    for o in oc:
                        nm = str(o.get("name"))
                        side = "D" if nm.lower() == "draw" else "H" if _soc_key(nm) == _soc_key(home) else "A"
                        pr[side] = _num(o.get("price"))
                    if len(pr) == 3:
                        imp = {k: _american_to_prob(v) for k, v in pr.items()}
                        s_ = sum(imp.values())
                        if s_ > 0:
                            for k in imp:
                                mk[k].append(imp[k] / s_)
                            wts.append(_book_w(bk.get("key")))
                        for k, v in pr.items():
                            if k not in best or _amer_to_dec(v) > _amer_to_dec(best[k][1]):
                                best[k] = (title, v)
                elif m.get("key") == "totals":
                    ov = [o for o in oc if str(o.get("name")).lower() == "over"]
                    un = [o for o in oc if str(o.get("name")).lower() == "under"]
                    if ov and un:
                        totals.append((title, _num(ov[0].get("point")), _num(ov[0].get("price")), _num(un[0].get("price")),
                                       _book_w(bk.get("key"))))
        break
    final, src = dict(model), "model only"
    if wts:
        mkt = {k: _wmedian(v, wts) for k, v in mk.items()}
        s_ = sum(mkt.values())
        mkt = {k: v / s_ for k, v in mkt.items()}
        # log-linear pool: mostly the market
        lp = {k: SOC_MODEL_W * math.log(max(model[k], 1e-6)) + (1 - SOC_MODEL_W) * math.log(max(mkt[k], 1e-6)) for k in mkt}
        z = sum(math.exp(v) for v in lp.values())
        final = {k: math.exp(v) / z for k, v in lp.items()}
        src = "books"
    else:
        mkt = {}
    labels = {"H": home, "D": "Draw", "A": away}
    bets = []
    for k in ("H", "D", "A"):
        if k in best:
            dec = _amer_to_dec(best[k][1])
            ev_ = final[k] * dec - 1
            bets.append({"market": "ML", "pick": labels[k], "line": best[k][1], "prob": final[k], "dec": dec,
                         "amer": best[k][1], "where": best[k][0], "ev": ev_, "ud": False, "note": "",
                         "ok": bool(ev_ >= SOC_MIN_EV and final[k] >= SOC_MIN_PROB),
                         "label": "Draw" if k == "D" else f"{labels[k]} to win"})
    if totals:
        line = _wmedian([t[1] for t in totals], [t[4] for t in totals])
        same = [t for t in totals if t[1] == line]
        po_m = float(M[tot > line].sum())
        pu_m = float(M[tot < line].sum())
        dv = [x for x in (_devig(t[2], t[3]) for t in same) if not np.isnan(x)]
        if dv:
            mo = float(np.median(dv))
            po = SOC_MODEL_W * po_m + (1 - SOC_MODEL_W) * mo * (po_m + pu_m)
            pu = SOC_MODEL_W * pu_m + (1 - SOC_MODEL_W) * (1 - mo) * (po_m + pu_m)
        else:
            po, pu = po_m, pu_m
        for side, pr_, col in (("OVER", po, 2), ("UNDER", pu, 3)):
            bt_ = max(same, key=lambda t: _amer_to_dec(t[col]))
            dec = _amer_to_dec(bt_[col])
            ev_ = pr_ * dec - 1
            bets.append({"market": "TOTAL", "pick": side, "line": line, "prob": pr_, "dec": dec, "amer": bt_[col],
                         "where": bt_[0], "ev": ev_, "ud": False, "note": "",
                         "ok": bool(ev_ >= SOC_MIN_EV and pr_ >= SOC_MIN_PROB),
                         "label": f"{side.title()} {line:g} goals"})
    bets.sort(key=lambda x: (-x["ok"], -(x["ev"] if x["ev"] == x["ev"] else -9)))
    scores = sorted(((float(M[i, j]), f"{i}-{j}") for i in range(6) for j in range(6)), reverse=True)[:6]
    fair = {k: _dec_to_amer(1 / max(v, 1e-6)) for k, v in final.items()}
    flags = []
    for t, nm in ((H, home), (A, away)):
        if f["games"].get(t, 0) < 8:
            flags.append(f"{nm}: few top-flight games on record (promoted or new) — rating is a starting guess")
    return {"lg": lg, "home": home, "away": away, "p": final, "model": model, "market": mkt, "src": src,
            "xg": (lh, la), "btts": btts, "over25": float(M[tot > 2.5].sum()), "scores": scores, "bets": bets,
            "fair": fair, "flags": flags, "when": str(pd.Timestamp(when or _day()).date()), "id": espn_id,
            "start": start, "status": status, "att": (f["att"][H], f["att"][A]), "def": (f["def"][H], f["def"][A])}


def soc_board(date=None, leagues=tuple(SOC_LEAGUES), progress=None):
    day = _day(date)
    cards, errs = [], []
    for i, lg in enumerate(leagues):
        if progress:
            progress(0.05 + 0.9 * i / len(leagues), f"Loading {SOC_LEAGUES[lg][3]}…")
        try:
            soc_build(lg)
            ms = [m for m in soc_espn(lg, day - pd.Timedelta(days=1), day + pd.Timedelta(days=1))
                  if _ten_et_day(m["date"]) == day]
        except Exception as err:  # noqa: BLE001
            errs.append(f"{SOC_LEAGUES[lg][3]}: {str(err)[:80]}")
            continue
        books = soc_book_odds(lg) if ms else []
        for m in ms:
            try:
                c = soc_predict(lg, m["home"], m["away"], when=day, books=books, espn_id=m["id"], start=m["date"],
                                status=m["status"])
                cards.append(c)
            except Exception as err:  # noqa: BLE001
                errs.append(f"{m['home']} vs {m['away']}: {str(err)[:60]}")
    cards.sort(key=lambda c: -max([b_["ev"] for b_ in c["bets"] if b_["ok"]] or [-1.0]))
    return {"date": str(day.date()), "cards": cards, "errors": errs}


def soc_render_card(c, open_=True):
    p = c["p"]
    sub = " · ".join(x for x in (SOC_LEAGUES[c["lg"]][3], _ten_time({"start": c.get("start")}), c.get("status")) if x)
    bar = ('<div style="margin-top:10px;display:flex;height:26px;border-radius:13px;overflow:hidden;font-size:12px;'
           'font-weight:700;color:#fff">'
           f'<div style="width:{p["H"] * 100:.0f}%;background:var(--se-accent);display:flex;align-items:center;padding-left:8px;white-space:nowrap">{p["H"]:.0%}</div>'
           f'<div style="width:{p["D"] * 100:.0f}%;background:#9ca3af;display:flex;align-items:center;justify-content:center">{p["D"]:.0%}</div>'
           f'<div style="width:{p["A"] * 100:.0f}%;background:#6b7280;display:flex;align-items:center;justify-content:flex-end;padding-right:8px">{p["A"]:.0%}</div></div>')
    tiles = ('<div class="row" style="margin-top:8px">' + _tile("Expected goals", f"{c['xg'][0]:.2f} – {c['xg'][1]:.2f}")
             + _tile("Over 2.5", f"{c['over25']:.0%}") + _tile("Both score", f"{c['btts']:.0%}")
             + _tile("Fair odds H/D/A", " / ".join(_fmt_amer(c["fair"][k]) for k in "HDA")) + "</div>")
    ok = [b_ for b_ in c["bets"] if b_["ok"]]
    if ok:
        b_ = ok[0]
        verdict = (f'<div class="verdict v-lean"><div class="big">{_e(b_["label"])}</div><div>{b_["prob"]:.0%} · '
                   f'{_e(b_["where"])} {_fmt_amer(b_["amer"])} · returns {b_["ev"]:+.0%} per bet on average</div></div>')
    else:
        verdict = ('<div class="verdict v-pass"><div class="big">Pass</div><div>No price beats the fair odds above.</div></div>')
    rows = "".join(f'<tr><td><b>{_e(b_["label"])}</b> {"✅" if b_["ok"] else ""}</td><td>{b_["prob"]:.0%}</td>'
                   f'<td>{_fmt_amer(b_["amer"])} {_e(b_["where"])}</td><td>{b_["ev"]:+.0%}</td></tr>' for b_ in c["bets"])
    bets = (('<table><tr><th>Bet</th><th>Chance</th><th>Best price</th><th>Avg return</th></tr>' + rows + "</table>")
            if rows else '<div class="sub">No odds posted yet — bet a side only if your book pays more than its fair odds.</div>')
    mk = c["market"]
    why = (f'<ul class="why"><li>Model alone: {_e(c["home"])} {c["model"]["H"]:.0%} · draw {c["model"]["D"]:.0%} · '
           f'{_e(c["away"])} {c["model"]["A"]:.0%}</li>'
           + (f'<li>Market (no-vig, {len(c["bets"]) and "books"}): {mk["H"]:.0%} / {mk["D"]:.0%} / {mk["A"]:.0%} — gets '
              f'{1 - SOC_MODEL_W:.0%} of the vote (it beats the model on these leagues)</li>' if mk else "")
           + f'<li>Attack / defense (higher attack, lower defense = better): {_e(c["home"])} {c["att"][0]:+.2f} / '
             f'{c["def"][0]:+.2f} · {_e(c["away"])} {c["att"][1]:+.2f} / {c["def"][1]:+.2f}</li>'
           + "<li>Most likely scores: " + ", ".join(f"{s_} ({p_:.0%})" for p_, s_ in c["scores"]) + "</li></ul>")
    flags = "".join(f'<div class="banner amber">{_e(x)}</div>' for x in c["flags"])
    return (f'<div class="card"><h3>{_e(c["home"])} vs {_e(c["away"])}</h3><div class="sub">{_e(sub)}</div>'
            f'{bar}{tiles}{verdict}{flags}<h4 style="margin-top:10px">Bets</h4>{bets}'
            f'<details{" open" if open_ else ""}><summary>Why</summary>{why}</details></div>')


def soc_render_board(bd):
    cards = bd.get("cards") or []
    head = "".join(f'<div class="banner amber">{_e(e)}</div>' for e in (bd.get("errors") or [])[:4])
    if not cards:
        return (f'<div class="se">{head}<div class="card">No big-five league games on {_e(bd.get("date"))}. '
                'Try another date, or check <b>Data check</b> below.</div></div>')
    good = [c for c in cards if any(b_["ok"] for b_ in c["bets"])]
    rest = [c for c in cards if c not in good]
    out = head + (f'<div class="banner blue">{len(cards)} games · {sum(1 for c in good for b_ in c["bets"] if b_["ok"])} '
                  f'bets clear the bar (≥{SOC_MIN_EV:.0%} average return at the best price).</div>')
    if good:
        out += '<div class="section">✅ Bets that clear the bar</div>' + "".join(soc_render_card(c, False) for c in good)
    if rest:
        out += '<div class="section">Every other game</div>'
        for c in rest:
            k = max(c["p"], key=c["p"].get)
            nm = {"H": c["home"], "D": "Draw", "A": c["away"]}[k]
            out += (f'<details class="card" style="padding:10px 14px"><summary>{_e(c["home"])} vs {_e(c["away"])}'
                    f'<div class="sub" style="font-weight:400">{_e(SOC_LEAGUES[c["lg"]][3])} · <b>{_e(nm)} {c["p"][k]:.0%}</b>'
                    f' · over 2.5 {c["over25"]:.0%}</div></summary>{soc_render_card(c, True)}</details>')
    return f'<div class="se">{out}</div>'


def soc_render_status():
    out = '<div class="se"><div class="card"><h4>Soccer data</h4><ul class="why">'
    for k, (ok, note) in sorted(_SOC_STATUS.items()):
        out += f'<li>{"✅" if ok else "⚠️"} <b>{_e(k)}</b> — {_e(note)}</li>'
    if not _SOC_STATUS:
        out += "<li>Nothing loaded yet.</li>"
    return out + ("</ul><div class='sub'>Tested on every 2024-25 and 2025-26 league game (refit weekly on earlier games "
                  "only): result log loss 0.989 vs 1.075 for a base rate, favorite right 52% of the time. "
                  "The market is sharper, so priced games lean on it.</div></div></div>")


def soc_bet_key(c, b_):
    return f"SOC|{c['home']} vs {c['away']}|{b_['label']}"


def soc_save(c, b_, source="me"):
    pid, new = _add_pick({
        "kind": "team", "source": source, "sport": f"SOC-{c['lg']}", "player": f"{c['home']} vs {c['away']}",
        "stat": b_["market"], "line": b_["amer"] if b_["market"] == "ML" else b_["line"], "pick": b_["pick"], "mult": 1,
        "prob": round(b_["prob"], 4), "raw_prob": round(b_["prob"], 4), "projection": round(c["xg"][0] - c["xg"][1], 3),
        "agree": "", "factors": f"where={b_['where']};mkt={c['src']}", "team": c["home"], "opponent": c["away"],
        "game_date": c["when"], "game_id": c.get("id") or "", "mv": MODEL_GEN})
    return (f"✅ Saved #{pid}: " if new else f"Already saved #{pid}: ") + f"{b_['label']} ({c['home']} vs {c['away']})"


def soc_grade(r):
    lg = str(r["sport"]).split("-", 1)[1] if "-" in str(r["sport"]) else "EPL"
    if lg not in SOC_LEAGUES:
        return None, None
    d = pd.Timestamp(r["game_date"])
    for m in soc_espn(lg, d - pd.Timedelta(days=1), d + pd.Timedelta(days=2)):
        if (r.get("game_id") and m["id"] == str(r["game_id"])) or \
                ({_soc_key(m["home"]), _soc_key(m["away"])} == {_soc_key(r["team"]), _soc_key(r["opponent"])}):
            if not m["completed"] or np.isnan(m["hg"]):
                return None, None
            hg, ag = int(m["hg"]), int(m["ag"])
            if r["stat"] == "ML":
                res = "D" if hg == ag else ("H" if hg > ag else "A")
                pick = str(r["pick"])
                want = "D" if pick == "Draw" else ("H" if _soc_key(pick) == _soc_key(m["home"]) else "A")
                return hg - ag, "WIN" if want == res else "LOSS"
            if r["stat"] == "TOTAL":
                return hg + ag, _grade(r["pick"], _num(r["line"]), hg + ag)
    return None, None


# ================================================================ APP =====
# Point-and-click version. Run the file and it opens with a link you can use
# on your phone. Needs:  !pip install gradio

def _capture(fn, *args, want_result=False, **kwargs):
    import contextlib
    import io
    buf, result = io.StringIO(), None
    try:
        with contextlib.redirect_stdout(buf):
            result = fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001
        buf.write(f"\n❌ {err}")
    text = buf.getvalue().strip() or "(nothing to show)"
    return (text, result) if want_result else text


def _blank(v):
    return None if v is None or str(v).strip() == "" else str(v).strip()


def parse_slate(text):
    """One pick per line:  NBA, Ty Jerome, PTS, 24.5   (+ optional team=Duke, date=2026-12-02)"""
    picks, bad = [], []
    for raw in str(text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [x.strip() for x in line.split(",")]
        if len(parts) < 4:
            bad.append(line)
            continue
        pick = {"sport": parts[0].upper(), "player": parts[1], "stat": parts[2].upper()}
        try:
            pick["line"] = float(parts[3])
        except ValueError:
            bad.append(line)
            continue
        for extra in parts[4:]:
            if "=" in extra:
                k, v = [x.strip() for x in extra.split("=", 1)]
                k = {"date": "game_date", "school": "team", "vs": "opponent"}.get(k.lower(), k.lower())
                if k in ("team", "game_date", "opponent"):
                    pick[k] = v
        picks.append(pick)
    return picks, bad


# ----------------------------------------------------------- visual cards

THEME_PRESETS = {"Purple": "#7c3aed", "Blue": "#2563eb", "Teal": "#0d9488", "Green": "#16a34a",
                 "Orange": "#ea580c", "Red": "#dc2626", "Pink": "#db2777", "Gold": "#ca8a04"}


def _css(accent):
    return """
:root { --se-accent: %s; }
:root, .dark, .gradio-container {
  --button-primary-background-fill: var(--se-accent) !important;
  --button-primary-background-fill-hover: color-mix(in srgb, var(--se-accent) 82%%, black) !important;
  --button-primary-border-color: var(--se-accent) !important;
  --button-primary-text-color: #fff !important;
  --color-accent: var(--se-accent) !important;
  --color-accent-soft: color-mix(in srgb, var(--se-accent) 16%%, transparent) !important;
  --checkbox-background-color-selected: var(--se-accent) !important;
  --checkbox-border-color-selected: var(--se-accent) !important;
  --slider-color: var(--se-accent) !important;
  --loader-color: var(--se-accent) !important;
  --link-text-color: var(--se-accent) !important;
  --border-color-accent: var(--se-accent) !important;
}
.se { color: var(--body-text-color); font-size: 14px; }
.se .card { border: 1px solid var(--border-color-primary); border-radius: 14px; padding: 14px;
            margin: 10px 0; background: var(--block-background-fill); }
.se .row { display: flex; flex-wrap: wrap; gap: 8px; }
.se .tile { flex: 1 1 90px; border-radius: 10px; padding: 8px 10px; background: var(--background-fill-secondary); }
.se .tile .k { font-size: 11px; opacity: .7; text-transform: uppercase; letter-spacing: .04em; }
.se .tile .v { font-size: 20px; font-weight: 700; }
.se .verdict { border-radius: 12px; padding: 12px 14px; color: #fff; margin: 8px 0; }
.se .verdict .big { font-size: 28px; font-weight: 800; line-height: 1.15; }
.se .v-lean { background: linear-gradient(135deg, #16a34a, #15803d); }
.se .v-thin { background: linear-gradient(135deg, #d97706, #b45309); }
.se .v-pass { background: linear-gradient(135deg, #6b7280, #4b5563); }
.se .v-skip { background: linear-gradient(135deg, #dc2626, #b91c1c); }
.se .chip { display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 12px; margin: 2px;
            background: var(--background-fill-secondary); }
.se .good { color: #16a34a; } .se .bad { color: #dc2626; } .se .warn { color: #d97706; }
.se .chip.good { background: rgba(22,163,74,.14); } .se .chip.bad { background: rgba(220,38,38,.12); }
.se .chip.warn { background: rgba(217,119,6,.14); }
.se .chip.acc { background: color-mix(in srgb, var(--se-accent) 18%%, transparent); color: var(--se-accent); font-weight: 600; }
.se ul.why { list-style: none; padding: 0; margin: 6px 0; }
.se ul.why li { padding: 6px 0; border-bottom: 1px solid var(--border-color-primary); line-height: 1.35; }
.se ul.why li:last-child { border-bottom: none; }
.se .mark { display: inline-block; width: 18px; font-weight: 800; }
.se table { width: 100%%; border-collapse: collapse; font-size: 13px; border: none !important; }
.se table tr { border: none !important; background: transparent !important; }
.se table th, .se table td { border: none !important; border-bottom: 1px solid var(--border-color-primary) !important;
                             background: transparent !important; }
.se th, .se td { padding: 6px 5px; border-bottom: 1px solid var(--border-color-primary); text-align: left; vertical-align: top; }
.se th { font-size: 11px; text-transform: uppercase; opacity: .65; letter-spacing: .03em; }
.se h3 { margin: 0 0 4px 0; font-size: 19px; } .se h4 { margin: 4px 0 6px 0; font-size: 15px; }
.se .sub { opacity: .7; font-size: 13px; }
.se .acc { color: var(--se-accent); }
.se .banner { border-radius: 10px; padding: 10px 12px; margin: 8px 0; font-weight: 600; }
.se .banner.red { background: rgba(220,38,38,.12); color: #dc2626; }
.se .banner.amber { background: rgba(217,119,6,.13); color: #b45309; }
.se .banner.blue { background: color-mix(in srgb, var(--se-accent) 12%%, transparent); }
.se details summary { cursor: pointer; font-weight: 600; margin: 6px 0; }
.se .projbar { position: relative; height: 38px; margin: 18px 4px 22px 4px; }
.se .projbar .track { position: absolute; top: 16px; left: 0; right: 0; height: 6px; border-radius: 3px;
                      background: var(--background-fill-secondary); }
.se .projbar .band { position: absolute; top: 13px; height: 12px; border-radius: 6px;
                     background: color-mix(in srgb, var(--se-accent) 30%%, transparent); }
.se .projbar .pin { position: absolute; top: 6px; width: 3px; height: 26px; border-radius: 2px; }
.se .projbar .lbl { position: absolute; font-size: 11px; white-space: nowrap; transform: translateX(-50%%); }
.gradio-container { max-width: 1120px !important; margin: 0 auto !important; }
.se .hero { border-radius: 18px; padding: 18px 20px; color: #fff; margin: 4px 0 6px 0;
            background: linear-gradient(135deg, var(--se-accent), color-mix(in srgb, var(--se-accent) 55%%, #0f172a)); }
.se .hero, .se .hero * { color: #fff !important; }
.se .hero-top { display: flex; gap: 14px; align-items: center; }
.se .hero .logo { font-size: 34px; width: 54px; height: 54px; border-radius: 14px; display: flex;
                  align-items: center; justify-content: center; background: rgba(255,255,255,.16); }
.se .hero .title { font-size: 26px; font-weight: 800; letter-spacing: .01em; line-height: 1.1; }
.se .hero .tag { opacity: .9; font-size: 13.5px; margin-top: 2px; }
.se .hchips { margin-top: 12px; display: flex; flex-wrap: wrap; gap: 6px; }
.se .hchip { font-size: 12px; padding: 4px 10px; border-radius: 999px; background: rgba(255,255,255,.18); }
.se .hchip.warn { background: rgba(251,191,36,.35); } .se .hchip.dim { opacity: .75; }
.se .guide { display: flex; flex-wrap: wrap; gap: 8px; margin: 2px 0 4px 0; }
.se .guide .step { flex: 1 1 200px; display: flex; gap: 10px; align-items: flex-start; padding: 10px 12px;
                   border-radius: 12px; background: var(--background-fill-secondary); font-size: 13px; line-height: 1.35; }
.se .guide .num { flex: 0 0 22px; height: 22px; border-radius: 50%%; display: flex; align-items: center;
                  justify-content: center; font-weight: 800; font-size: 12px; color: #fff; background: var(--se-accent); }
.se .guide .tip { flex: 1 1 100%%; font-size: 12.5px; opacity: .8; padding: 0 4px; }
.se .section { font-size: 15px; font-weight: 700; margin: 14px 0 2px 0; }
button.lg, button.primary { border-radius: 12px !important; }
.tab-nav button, button[role="tab"] { font-weight: 600 !important; }
""" % accent + APP_CSS.replace("ACCENT", accent)


# ============================================================ APP LOOK (phone first) =====
# Pythia used to look like a row of spreadsheet tabs. Now: a sticky header, a bottom tab bar
# like a phone app, cards instead of boxes, pill buttons, and type big enough for a phone.
APP_ICON_PNG = "iVBORw0KGgoAAAANSUhEUgAAALQAAAC0CAIAAACyr5FlAAAP40lEQVR42u1dTXAc13Hufm9mdmcXC4AAY0Ky5KRkGmYsioQgpyRS4o+qnJRFJxFt35xDZFvyj3LVIYkrJ1cqF/nsVKUqt5xSlqlyQqkSyyRIkSYTEaQdW6Yoya4SpRBUiCUB7M7szszrzmEAEKJIYGa5szuz6O9GAuh9++abft/r7tcPv7fnGggEt4OSKRDcCRYDyywIbk8OEHIIhByC9MuKcEMgnkMgglQgnkMgmkMgnkMg5BCIIBUMiucQ0SG4s+cQCERzCERzCERzCECKfQSyrAhEkArEcwgGRJDKJAjEcwhEcwiEHIJeFPsIOQQgQTCBCFKBaA6BaA6BaA6BLCsCEaSCAfEcAgAGVCsvCQITACOgeI5NL0gRGTW0Pc0MSrMJsVw1qJgIxXNsXnIoxQwYtFQU4ic/7R346pXaWDjzo3vePj/MhOWKQdzUFNmkmkMpYACvqZXiex/w9vzp1d376+WKIcLtuxcvnR8++eOJty8Mm0iVK0ZpILMpfepfPXxhs8gKQABWCpih5WlUMPnwwr7DVx94aMlxqdXUsZNA4HLVGIPv/Wbo3GtbL8yMtRq6PGSUYiKIjcDm0CP4/NT5TfE9AVAzMPhNjQo+O7247/DVyelFVNz2NREqddODEiEil1xSmj94p3Lq5W0XTmxpNXW5apRmNrhJnC0+PzU7+IuIZjLYampl8eT04v7DH05OL6KCVlMzwFpafMTVEDKD4xrL5g/eqbz+8id+cWKL39RuTBHCgZfy+PzUuYGmBZABv6ErNbNz742pg9c/u0wLxYB3osVHKMLAhGsp8suTo96SLrlkOUw0yIIevztQ5FhVA6w0kEG/odwhM7X/xhNP/9992z1jsO0lpcXHKVJyjbb4yu/cX7w+evbV8fpcqVwxlsNMwIwrNMEBIsfuNwYtaKHARNjytFs1UweuP/H0tfu2e2GIga8R1wS7OqAeAzM6JXJKVL/qnH11/Mwr4/WrTtldS5EBmszv7P7vQaEFoOIoUO2Wqo1GO/cs7Du8hhaKsUsPLvYilkNll+pXnTOvjJ15dbw+55QrZDtEA6RF8Du7/2sgaAFRgC1fjW0L9zw1//kvXB+/JzARtLtKi9tTpEL1uZgiY/W5klMixyWmQTiDjN/efbbQtFAKwgDbnhqbCB97qv7YF+tbtgVBS4WBQsyEFneiyLX/dS6cGJ09NvreW67t8ApFsLiSFb+9q5DkiP1B0FJBW41tCx57qr7nqetjE0HLU1GgMvIWSSjiLekLMyMnX956+e2yZXPJpfinBSXHmWLtRhQCKm77KgrVvQ+0pvYtPNY/WnycIkqzWzV+U1+YGTlxZPz9t13LoVWKFCu2it/a9fNiaYu2r6IQ7/+Mv+/p+tT+hUrNtP0+0+IWkEGl2R0yfkOfnxk5+fLY5Uuu0lyuEgIQCTkyWETavooCvH+yte/p+YcPLMYvKBnMDy1uSxFvSf/PqeFzx0bemq0yYblqEKAQyV58btfpPAe0lGJmaHuaCO7b3tp/uP7wgcX4pYxnP+fzu0yRqjERXpwdmnlp7OK5ISYoVw0iEGGes3j43EOnIMfFFq2mQoQ//KPGnkM3JqealeHC0OIWiiByuUpMcPFcdeal8YvnqsxQrhIik8kpO/DZh17PYbEFAPhNhQp2TDcPfrW+Y7qpNLQ8VThafIQihAgrFJmtHv/R2FuzVRNhuWqUBja52/LmihzLCZG2r1DxjmkvpkWqPFkRKAIIsEqRcz8b/uWpmrek3CFSmsnkKDuDzz50Mg+5MqXZRNjyVMml7bv8g1++vuORVVos+5JBwipFlObLl8onjmyZnal5DeUOkdZMJhebXvzmzhN5KLbwG8odoumDS/v+/MYnP91Wg0uLWygCjCWXLIcuXyrPHBmdPV6LpyIPJSP4zZ0z/arNUioutohp0Thw+Mb9n2lHIQYtHHha3K4egCyHL18qzRwZnT0+5DVU2eX+lozgN3Ye71uezFOVmpk+2DhweOFTk+0owLav4pz7JsRairz3Vun1fxv51dnK/BW7XKGVeoCBJsdKVh1bntp6b/jIwcYjTzZ+f8cKLXIZy+oXRWyH5ufs068Mnz46PD9nrVCkpwsNfv3BY71Kn3IYqJaP4xPR44cW9x5a2joRBm3V9hEVCC3ulMmbn7NPH62diinisu0QMTL1iBw/y9xbIIQBtn0cn4j2Hlp6/EtL4xNRy8MwUEq8RSKK8Pycderfa6eP1ubnbKdMTomZM19o8OsPvpbVBhUBEdo+mgi33hM9+ieNJ760NDYRtVdoIYdRE04lEdoOlSo8P2edPlqbPVH94F3bsrnkLlMko4nEZ7IhByJEEUQBfmoyePIrS7v2NmtbTOCrMEClQGjREUXAdrjkUnNJz85Uj/+49t4lx3LYyuzmC3zmwZ9mk02A0a305FeWHnnSc6vU8pSJYFlbsJCjw1ghMzCB0uBWyW+qc8cqx16q3bimlM6GHH/5uf/MKs2uQssO/aaiCFGz8KHLyV6L3SpFoU1kZxQJyeSUPSpse9HOx39vcnoszpgIsvDNAHhptv6rU9dKFc3ExbgAUClo+dHUwfFD3/gDeYqZ4ug/4xs/nSsP6SwKzLLqz4EIbS8yEZuItSVLSvcRT2zbixBjScLF6OzDDMwMiDEthBwZQVsIiLyCAnX2YelT2KttDGflObIkh6DH/CiCIBWnMQjUyOpeWQZgYmYyTEayJxltZRkROI6LZZNoyaRhHAMQs1VSSqPSQg3IpoIOAcAqKVpOsBREczCDZeOV3zbePDtPhoUfGXkOpfHKbxuWjcyZLCz4tR0/ySrxFlAUMqAIEMiqBx6DZaPlqIwSb1ll9GLnYTtyK0PWNR+cReA88w7Gy6Gw23qV5CbS+iuxnPOt7PqJZzZEyciuNGLSHD8DIEWUKFCIoDWmqRtgE1GSlwgxFuBJB8zMFFGydBWi6nW5Q697nzOT42qnlChR2/KiKKQVfmxsuVKztKWSvIF+I0web0aE2qiT5A03EfnNKPmALVuVR+wkYwjaJmiZhJYL2ftca1yoB3/xrQf/7LnJ9RNyRKwUvvjdsxdm5irD9oaeRiG2vOiFHz664/Nb19kfMQMieEvhXx8+tnQ9sKwNehEjQBRxbYvzD0cOVmp2/Ofr7B0uvnHt75855VZt2oh5SqG/GE0dmHjhh4/GX3b9BNtP/unSv7z465GxkjHcy7vse+s5iB3Xqg4nel1ubtI2HCQCM1dqdhLLWiOu2tyQHcwIXBt1ytWN76ap1OykAwZgZsvGhFPhuBZTUsuF1BzxNyMiZkjiOSjxfMS/YyJmhg09RxQtBxSTBAfiAUTRSinvup7DRJxqwMTEDEk8RyzTuLevco81x/KSGRemr7OKr/kpQ6I0HgLwqtk0lhNlEFf/6k6W13xuigFnMxUFvoyHIat8dAeWIYM0YqoBZ2S5gNd4LUc+En9i/PtJKllWYirJLS9b3XAsKetoONWAOzLMA3yvbNrvVpzme6lBOS+R6elWNr1bXNV3nEQ2cmqzSQRpkl3NLcNIOOAUz5vXGB9szcGiOTKeiuJqjk7WWc7Gctc1B6TUHN23XOitLGX5IqZdvznLHVbXzVKPlYfqa+1jf20SdF828iCVavdYkKardVwVdwkFKXRiOdFvdmA5oXRN446yKgfMybKScIvQM0HaddmYpSDlPgjS3raqSfPtVjVjAtmYLuvAiV1Hx5aT/Rp339cV2HOk/rjB9hyQ7/B5HzRHHpbwTDRHT0QSi+cQzZGLxFvPNUcqiZ5KGXC/NUdKs+nEjGgO8Rw58hxCDiFHIQVpyiRnionLLAjGKRV0zgVp70VHJ1PNieQJdP0hZhfoSGk5uf4qbIExdJBrSlwGnMlylZHr5ywzkIXWHBI+L0o9R44Tbxkt4ZzC+y9LGe6/SILNoTlShCNSLuGdBDqgT4EOAM4okQybosCY82GZC/gFi7qsQGbLSqpZTrOsQAeb5O4uK7Ap6jlSqzBK/CeFE6QEIkjXcp+kEqzTSjDqhyAdiJ1sWrOpIhLQ0Zj7uKkvsuaQ8DmkPzIv9RwSBNv0WVmJkMqJtzud2QLo+6H15GfWUw05w7YA/TjxJn1CBSJIRZCKIBVBWnDN0Yky4MzO70MhTtknVzNF1xzSKL8YkybLiiwrOROkG6pBvqld0+i7jc7W8mqdT0pBmnTAnFqQJrTcL0Ha6zsgUCEiWLZav8kwxC3g0ygUbSHiejeVxg09lz86oWXm+E/W7xZ685LUNANGAFzu0r9OG2cVX/Ldj1sTeitIAbnlh42FtjGktVq/g3EUmrhvdSJ9h9BYDBoL7Q07GDcX28sNgZMIUgAiWqz7JqINOxg3FgNOPGBAiELTWGhv0MHYkNaq5YeAvRak+Mf3/aDHl8eUyrZT1kkuh/CbYRRSwgtJmKEy5GgLN7TMDN5SO/kkI0KlVtpgGAyAYCL2GkHyAVu2cqt2grs3IGiZdivE3t6l2H3Nsf6lFggYhlG7HSa7b0VpO8V0+F6Q8MXSlko1zY3FVjIaYaoBE/PSQivhfSuWrXijW9+661esLl+0w3zjWnPjOw4QMrqaKCPLhRhwZcixHc3ctQt7uqY5EICISq797N/sd8rWejcMCDJYrBHxP/7115ffrTsl3a1n2r04ByIRlVzr2b/dL0+rL3jzjQ/effPDkqvZcA6DYMxMC/Pe0Eg55rI8sN4g3u+EoUHsZqCsm2dl40FpS2lLCTl6CYw3w5i6W2MPT7z1uPGM4O4P7/dsK9vj4K4g65qPLmsOybj23W90V3NwV4fGZDiOxojk6KUghTRpv34camJGgKGRkkp337PgbhHnkrRWzNRF9921ZYUBADkMzZnX3nGrjsTAeuo5GBTCjbqnteLu7VfwwD3fv4u4120UUdsPlwO4Ij96eyWrU7a0VrfM+91sXKy7CXgZc5v/d8q2PKz+yFHiKKKPZeyg44BTh4KUGSwLhlwl3iFnDuTWf/s+RVGHm4NOgmBKgefR5x51/+7Fbb7HSg5G5XQLA24Fv//C1fNn/UpVEfXEczAAMWsLRka1bQs58kuOShW1BcQdBk3vSnNEEUeRkCO/5IgiuJv0fcdbWY53K+uX3Qr6KUBuPpoON7edFPusOdIuG9a8M2TNUbkeeg5mNoaNYUnE5nZZMctVpR17jo4FqQ1bxizHIdEcuSVHdUhpu7eClBkcB6+8H/zjDz4MQ0mwQW7z97aNV94PHAc78+649xPf60zsRBF7DZL8Ws5z+JUhZVkdkqNDzRFHSEfHtMx//rP5HavCzrOyzGCMaFEY7LZPAkEu+nMIiuU5JEwhEM8hEM0hEM8hEM0hEM8hEHIIRJAKBsVziOYQ5KFJrUA0h0A0h0A0h0CWFYFAlhWBeA6BbGUFIkgFojkEojkEQg6BFPsIBhVyCFogW1mBaA5BF/H/rY5QgAsSG6kAAAAASUVORK5CYII="
APP_PAGES = {"slips": "Quick slips", "best": "Best bets", "prop": "One prop", "entry": "Entry",
             "games": "Games", "tennis": "Tennis", "picks": "My picks", "backtest": "Backtest",
             "help": "Help", "settings": "Settings", "more": "More", "soccer": "Soccer"}
APP_CSS = """
:root, .gradio-container {
  --p-acc: ACCENT;
  --p-bg: #F5F3FA; --p-card: #FFFFFF; --p-card2: #F0EDF7; --p-ink: #1C1828; --p-muted: #6F6982;
  --p-line: #E6E1EF; --p-shadow: 0 1px 2px rgba(28,24,40,.05), 0 8px 24px rgba(28,24,40,.06);
  --p-serif: "Cormorant Garamond", Georgia, serif; --p-sans: "Instrument Sans", system-ui, -apple-system, sans-serif;
  --body-background-fill: var(--p-bg) !important; --background-fill-primary: var(--p-bg) !important;
  --block-background-fill: var(--p-card) !important; --block-border-width: 0px !important;
  --block-radius: 18px !important; --block-shadow: var(--p-shadow) !important; --block-padding: 14px !important;
  --block-label-background-fill: transparent !important; --block-label-border-width: 0px !important;
  --block-title-background-fill: transparent !important; --block-title-text-color: var(--p-muted) !important;
  --block-title-padding: 0 2px !important; --block-title-radius: 0 !important; --block-title-border-width: 0px !important;
  --block-info-text-color: var(--p-muted) !important;
  --block-title-text-weight: 600 !important; --panel-background-fill: transparent !important;
  --input-radius: 12px !important; --input-background-fill: var(--p-card2) !important;
  --input-border-width: 0px !important; --input-shadow: none !important;
  --button-large-radius: 999px !important; --button-small-radius: 999px !important; --button-medium-radius: 999px !important;
  --button-secondary-background-fill: var(--p-card2) !important; --button-secondary-border-color: transparent !important;
  --layout-gap: 12px !important; --form-gap-width: 0px !important;
  --font: var(--p-sans) !important; --body-text-size: 15px !important;
}
.dark, .dark .gradio-container, body.dark {
  --p-bg: #0E0C14; --p-card: #191623; --p-card2: #221E2F; --p-ink: #F2EFF8; --p-muted: #A29CB5; --p-line: #2A2638;
  --p-shadow: 0 1px 2px rgba(0,0,0,.4), 0 8px 24px rgba(0,0,0,.25);
}
html, body { background: var(--p-bg) !important; }
.gradio-container { max-width: min(780px, 100vw) !important; width: 100% !important; overflow-x: hidden;
                    padding: 0 12px calc(96px + env(safe-area-inset-bottom)) 12px !important;
                    font-family: var(--p-sans) !important; }
.gradio-container .main, .gradio-container .wrap, .gradio-container main, .gradio-container .column { min-width: 0 !important; }
#phead, #phead * { min-width: 0; }
footer { display: none !important; }
/* the old tab strip is hidden: the bottom bar moves you around */
#ptabs > .tab-wrapper, #ptabs > div > .tab-wrapper, #ptabs .tab-wrapper:first-child { display: none !important; }
#ptabs { border: none !important; background: transparent !important; padding: 0 !important; }
#ptabs > .tabitem, #ptabs .tabitem { padding: 0 !important; border: none !important; background: transparent !important; }
/* header */
#phead { position: sticky; top: 0; z-index: 45; margin: 0 -12px !important; padding: 0 !important;
         background: color-mix(in srgb, var(--p-bg) 86%, transparent) !important; box-shadow: none !important;
         backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border-radius: 0 !important; }
#phead .html-container, #phead .prose { padding: 0 !important; }
.se .phead { padding: calc(10px + env(safe-area-inset-top)) 14px 8px 14px; }
.se .phead .top { display: flex; align-items: center; gap: 10px; }
.se .phead .plogo { width: 34px; height: 34px; border-radius: 10px; flex: 0 0 34px; background-size: cover;
                    box-shadow: 0 2px 8px color-mix(in srgb, var(--p-acc) 35%, transparent); }
.se .phead .pname { font: 600 25px/1 var(--p-serif); letter-spacing: .01em; color: var(--p-ink); }
.se .phead .ppage { font-size: 13px; color: var(--p-muted); margin-left: auto; font-weight: 600; }
body[data-page] .se .phead .ppage::after { content: attr(data-x); }
.se .phead .pchips { display: flex; gap: 6px; overflow-x: auto; scrollbar-width: none; margin-top: 8px; }
.se .phead .pchips::-webkit-scrollbar { display: none; }
.se .phead .pchip { flex: 0 0 auto; font-size: 11.5px; padding: 3px 9px; border-radius: 999px; white-space: nowrap;
                    background: var(--p-card2); color: var(--p-muted); }
.se .phead .pchip.warn { background: rgba(217,119,6,.15); color: #b45309; }
.se .phead .pchip.ok { background: color-mix(in srgb, var(--p-acc) 13%, transparent); color: var(--p-acc); }
/* bottom tab bar */
#pnav { position: fixed !important; left: 0; right: 0; bottom: 0; z-index: 60; margin: 0 !important; gap: 0 !important;
        display: grid !important; grid-template-columns: repeat(5, 1fr); padding: 4px 6px calc(4px + env(safe-area-inset-bottom)) 6px !important;
        background: color-mix(in srgb, var(--p-card) 88%, transparent) !important; border-radius: 0 !important;
        border-top: 1px solid var(--p-line) !important; box-shadow: 0 -6px 24px rgba(0,0,0,.06) !important;
        backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); flex-wrap: nowrap !important; }
#pnav > * { min-width: 0 !important; }
#pnav button.navb { background: transparent !important; border: none !important; box-shadow: none !important;
                    color: var(--p-muted) !important; white-space: pre-line !important; line-height: 1.2 !important;
                    font-weight: 600 !important; padding: 6px 2px !important; min-width: 0 !important;
                    border-radius: 14px !important; transition: color .2s, background .2s, transform .15s; }
#pnav button.navb { font-size: 21px !important; display: flex !important; flex-direction: column !important;
                    align-items: center !important; gap: 1px !important; }
#pnav button.navb::after { font-size: 11px; font-weight: 600; letter-spacing: .01em; }
#nav-slips::after { content: "Slips"; } #nav-best::after { content: "Best bets"; } #nav-tennis::after { content: "Tennis"; }
#nav-picks::after { content: "My picks"; } #nav-more::after { content: "More"; }
#pnav button.navb:active { transform: scale(.94); }
#pnav button.navb.on { color: var(--p-acc) !important; background: color-mix(in srgb, var(--p-acc) 11%, transparent) !important; }
/* the More page */
.gradio-container button.menu-item { justify-content: flex-start !important; text-align: left !important; width: 100% !important;
       background: var(--p-card) !important; box-shadow: var(--p-shadow) !important; border-radius: 16px !important;
       padding: 16px 18px !important; font-size: 15.5px !important; font-weight: 600 !important; color: var(--p-ink) !important; }
.se .pg-title { font: 600 32px/1.1 var(--p-serif); margin: 10px 2px 2px 2px; color: var(--p-ink); }
/* cards, type, buttons */
.se { font-family: var(--p-sans); }
.se h3 { font-family: var(--p-serif); font-size: 24px; font-weight: 700; }
.se .section { font-family: var(--p-serif); font-size: 22px; font-weight: 700; margin: 18px 2px 4px 2px; }
.se .card { border: none !important; border-radius: 18px !important; box-shadow: var(--p-shadow); background: var(--p-card) !important; }
.se .tile { border-radius: 14px; background: var(--p-card2); }
.se .verdict { border-radius: 16px; }
.se .banner { border-radius: 14px; }
.gradio-container button.primary, .gradio-container button.lg { min-height: 50px; font-size: 16px !important; font-weight: 700 !important; }
.gradio-container button.primary { box-shadow: 0 6px 18px color-mix(in srgb, var(--p-acc) 30%, transparent) !important; }
.gradio-container button { transition: transform .12s ease !important; }
.gradio-container button:active { transform: scale(.97); }
.gradio-container input, .gradio-container textarea, .gradio-container select { font-size: 16px !important; }
.gradio-container .form { background: var(--p-card) !important; border-radius: 18px !important; box-shadow: var(--p-shadow); }
.gradio-container .block.padded { border-radius: 18px !important; }
.gradio-container label > span, .gradio-container .block-title { font-weight: 600 !important; }
.gradio-container .html-container, .gradio-container .prose { padding: 0 !important; }
.gradio-container .block:has(> .html-container), .gradio-container .block:has(.html-container) {
       background: transparent !important; box-shadow: none !important; padding: 0 !important; }
/* "how this works" boxes fold away */
.se details.guide-d { margin: 4px 2px 6px 2px; }
.se details.guide-d > summary { list-style: none; font-size: 13px; color: var(--p-muted); font-weight: 600; cursor: pointer; }
.se details.guide-d > summary::-webkit-details-marker { display: none; }
.se details.guide-d > summary::before { content: "ⓘ  "; }
.se details.guide-d[open] > summary { margin-bottom: 6px; }
.se .guide .step { background: var(--p-card); box-shadow: var(--p-shadow); }
@media (max-width: 640px) {
  .gradio-container .row, .gradio-container .flex-wrap { gap: 10px !important; }
  .se .tile .v { font-size: 18px; }
  .se .verdict .big { font-size: 24px; }
  .se table { font-size: 12.5px; }
}
@media (prefers-reduced-motion: reduce) { .gradio-container button, #pnav button.navb { transition: none !important; } }
"""
APP_HEAD = """
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#5b21b6">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Pythia">
<link rel="apple-touch-icon" href="data:image/png;base64,ICON">
<link rel="icon" type="image/png" href="data:image/png;base64,ICON">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Instrument+Sans:wght@400;500;600;700&display=swap">
<script>
(function () {
  var PAGES = PAGES_JSON;
  window.pyNav = function (nav, page) {
    page = page || nav;
    document.body.dataset.page = page;
    document.querySelectorAll('#pnav button').forEach(function (b) { b.classList.toggle('on', b.id === 'nav-' + nav); });
    document.querySelectorAll('.ppage').forEach(function (e) { e.textContent = PAGES[page] || ''; });
    try { window.scrollTo({ top: 0, behavior: 'instant' }); } catch (e) { window.scrollTo(0, 0); }
  };
  // the header is re-drawn every few seconds — keep the page name on it
  new MutationObserver(function () {
    var p = document.body && document.body.dataset.page;
    if (!p) return;
    document.querySelectorAll('.ppage').forEach(function (e) { if (e.textContent !== (PAGES[p] || '')) e.textContent = PAGES[p] || ''; });
  }).observe(document.documentElement, { childList: true, subtree: true });
  var tries = 0, t = setInterval(function () {
    if (document.querySelector('#pnav button') || ++tries > 120) { clearInterval(t); if (!document.body.dataset.page) window.pyNav('slips'); }
  }, 250);
})();
</script>
""".replace("ICON", APP_ICON_PNG).replace("PAGES_JSON", json.dumps(APP_PAGES))


def _e(x):
    import html as _h
    return _h.escape(str(x))


def _pct(p):
    return "—" if p is None or (isinstance(p, float) and np.isnan(p)) else f"{p:.0%}"


def _tile(k, v, cls=""):
    return f'<div class="tile"><div class="k">{_e(k)}</div><div class="v {cls}">{v}</div></div>'


def _verdict_cls(verdict):
    v = verdict.upper()
    return "v-skip" if v.startswith("SKIP") else "v-lean" if v.startswith("LEAN") else \
        "v-thin" if v.startswith("THIN") else "v-pass"


def _bars_svg(games, line):
    """Last-10 games as bars against the line."""
    if not games:
        return ""
    vals = [g_["value"] for g_ in games]
    top = max(max(vals), line) * 1.15 or 1
    W, H, pad = 320, 130, 16
    bw = (W - 2 * pad) / len(vals)
    ly = H - 22 - (line / top) * (H - 40)
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="max-width:520px;display:block">']
    for i_, g_ in enumerate(games):
        v = g_["value"]
        h = (v / top) * (H - 40)
        x = pad + i_ * bw + 3
        y = H - 22 - h
        col = "#16a34a" if v > line else "#dc2626" if v < line else "#9ca3af"
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw - 6:.1f}" height="{max(h, 1):.1f}" rx="3" fill="{col}" opacity=".85"/>')
        out.append(f'<text x="{x + (bw - 6) / 2:.1f}" y="{y - 3:.1f}" font-size="10" text-anchor="middle" '
                   f'fill="currentColor">{v:g}</text>')
        out.append(f'<text x="{x + (bw - 6) / 2:.1f}" y="{H - 8}" font-size="8.5" text-anchor="middle" '
                   f'fill="currentColor" opacity=".6">{"" if g_["home"] else "@"}{_e(str(g_["opp"])[:4])}</text>')
    out.append(f'<line x1="{pad}" x2="{W - pad}" y1="{ly:.1f}" y2="{ly:.1f}" stroke="var(--se-accent)" '
               f'stroke-width="2" stroke-dasharray="5 4"/>')
    out.append(f'<text x="{W - pad}" y="{ly - 4:.1f}" font-size="10" text-anchor="end" fill="var(--se-accent)" '
               f'font-weight="700">line {line:g}</text></svg>')
    return "".join(out)


def _projbar(r):
    lo_v = max(0.0, min(r["projection"] - 1.6 * r["spread"], r["line"] * 0.6))
    hi_v = max(r["projection"] + 1.6 * r["spread"], r["line"] * 1.4)
    span = (hi_v - lo_v) or 1

    def pos(x):
        return max(0.0, min(100.0, (x - lo_v) / span * 100))
    b1, b2 = pos(r["projection"] - r["spread"]), pos(r["projection"] + r["spread"])
    return (f'<div class="projbar"><div class="track"></div>'
            f'<div class="band" style="left:{b1:.1f}%;width:{b2 - b1:.1f}%"></div>'
            f'<div class="pin" style="left:{pos(r["line"]):.1f}%;background:#9ca3af"></div>'
            f'<div class="lbl" style="left:{pos(r["line"]):.1f}%;top:-12px">line {r["line"]:g}</div>'
            f'<div class="pin" style="left:{pos(r["projection"]):.1f}%;background:var(--se-accent)"></div>'
            f'<div class="lbl acc" style="left:{pos(r["projection"]):.1f}%;top:34px;font-weight:700">'
            f'projection {r["projection"]:.1f}</div></div>'
            f'<div class="sub" style="text-align:center">shaded = his typical range (±{r["spread"]:.1f})</div>')


def _reason_list(reasons, side, other_label="OVER/UNDER"):
    """reasons: [(tag, text)] — split into for / against / info relative to `side`."""
    pro = [t for tag, t in reasons if tag == side]
    con = [t for tag, t in reasons if tag not in ("•", side)]
    info = [t for tag, t in reasons if tag == "•"]
    h = ""
    if pro:
        h += f'<h4 class="good">Why {_e(side)} ({len(pro)})</h4><ul class="why">' + "".join(
            f'<li><span class="mark good">▲</span>{_e(t)}</li>' for t in pro) + "</ul>"
    if con:
        h += f'<h4 class="bad">Against it ({len(con)})</h4><ul class="why">' + "".join(
            f'<li><span class="mark bad">▼</span>{_e(t)}</li>' for t in con) + "</ul>"
    if info:
        h += f'<details><summary>Other context ({len(info)})</summary><ul class="why">' + "".join(
            f'<li><span class="mark info">•</span>{_e(t)}</li>' for t in info) + "</ul></details>"
    return h


def render_prop(r):
    if not r:
        return ""
    vs = "vs" if r["home"] else "@"
    head = (f'<div class="card"><h3>{_e(r["player"])} <span class="acc">{_e(r["stat"])} {r["line"]:g}</span></h3>'
            f'<div class="sub">{_e(r["sport"])} · {vs} {_e(r["opponent"])} · {_e(r["game_date"])}'
            + (f' · <span class="chip warn">⚠️ {_e(r["status"])}</span>' if r["status"] else "")
            + (f' · <span class="chip acc">×{r["mult"]:.2f} payout</span>' if abs(r.get("mult", 1) - 1) > 0.001 else "")
            + "</div>" + (f'<div style="margin-top:4px">{_edge_chips(r)}</div>' if _edge_chips(r) else ""))
    v = (f'<div class="verdict {_verdict_cls(r["verdict"])}"><div class="big">{_e(r["pick"])} {r["prob"]:.0%}</div>'
         f'<div>{_e(r["verdict"])}</div></div>')
    warns = ""
    if r.get("missed"):
        warns += (f'<div class="banner amber">Hasn\'t played his team\'s last {r["missed"]} game(s) — '
                  f'last played {_e(r["last_played"])}.</div>')
    if r.get("no_role"):
        warns += (f'<div class="banner amber">No recent role — {_e(r["no_role"])}. He played (not a DNP), but '
                  'a line on him usually means his role is changing, which the model can\'t see.</div>')
    if r.get("sanity"):
        warns += f'<div class="banner amber">⚠️ {_e(r["sanity"])}</div>'
    tiles = '<div class="row">' + "".join([
        _tile("Season", f'{r["season_avg"]:.1f}'), _tile("Last 5", f'{r["l5"]:.1f}'),
        _tile("Last 10", f'{r["l10"]:.1f}'),
        _tile("Hit rate L10", f'{r["hits"]}/{r["n_recent"]}', "good" if r["hits"] >= 6 else "bad" if r["hits"] <= 4 else ""),
        _tile("Rest", f'{r["rest"]}d', "bad" if r["rest"] <= 1 and r["sport"] in ("NBA", "CBB") else ""),
        _tile("Reasons", f'<span class="good">{r["agree"]}</span>–<span class="bad">{r["against"]}</span>')]) + "</div>"
    chart = (f'<div class="card"><h4>Last {len(r["recent_games"])} games vs the line</h4>'
             f'{_bars_svg(r["recent_games"], r["line"])}{_projbar(r)}</div>')
    # adjustments
    pr_ = r.get("parts") or {}
    if r.get("new_proj") and pr_.get("form") is not None and np.isfinite(pr_.get("form", np.nan)):
        u_ = "minutes" if r["sport"] in ("NBA", "CBB") else "touches"
        rows = [(f"Projection: recent {u_} × per-{u_[:-1] if u_ == 'minutes' else 'touch'} form "
                 f"{pr_['form']:.1f} ({FORM_WEIGHT.get(r['sport'], 0.75):.0%}) + older blend {pr_.get('old', np.nan):.1f}",
                 f'{r["base"]:.1f}', "")]
    else:
        rows = [("Model (ML · form · per-minute)", f'{r["base"]:.1f}', "")]
    for label, f in r["adj"]:
        rows.append((label, f"×{f:.3f}", "good" if f > 1 else "bad"))
    if r["total_adj"] != r["raw_adj"]:
        rows.append((f"(game factors capped at ×{r['total_adj']:.3f})", "", "warn"))
    lu_ = r.get("lineup")
    if lu_ and (r.get("tm_detail") or r.get("back_detail")):
        f_ = r.get("lineup_f", 1.0)
        u_l = lu_.get("unit", "min")
        rows.append((f"👥 Teammates in/out: {lu_['out_min']:.1f} {u_l} of regulars out, {lu_['back_min']:.1f} back "
                     "(vs his recent games)", f"×{f_:.3f}", "good" if f_ > 1 else "bad"))
        for d_ in r.get("tm_detail", []):
            rows.append(("   out: " + d_, "", "warn"))
        for d_ in r.get("back_detail", []):
            rows.append(("   back: " + d_, "", "warn"))
    if r.get("lineup") is None and r.get("tm_detail") and abs(r.get("lineup_f", 1.0) - 1) >= 0.005:
        f_ = r.get("lineup_f", 1.0)
        rows.append(("👥 Teammates out (own cap, not squeezed by the game factors)", f"×{f_:.3f}", "good" if f_ > 1 else "bad"))
        for d_ in r.get("tm_detail", []):
            rows.append(("   " + d_, "", "warn"))
    for label, f in r.get("role", []):
        if r.get("role_applied", True):
            rows.append(("🔁 " + label, f"×{f:.3f}", "good" if f > 1 else "bad"))
        else:
            rows.append(("🔁 " + label + " (already in his recent minutes)", "", ""))
    for label, f in r["health"]:
        rows.append(("🩹 " + label, f"×{f:.3f}", "bad"))
    for n_ in r.get("sev_notes", []):
        rows.append(("   " + n_, "", "warn"))
    rows.append(("After adjustments", f'{r["model_projection"]:.1f}', ""))
    rows.append((f"Blended {PROP_MARKET_WEIGHT:.0%} with the line", f'<b>{r["projection"]:.1f}</b>', "acc"))
    adj_tbl = '<div class="card"><h4>How the number was built</h4><table>' + "".join(
        f'<tr><td>{_e(a)}</td><td class="{c}" style="text-align:right">{b}</td></tr>' for a, b, c in rows) + "</table></div>"
    ladder = '<div class="card"><h4>Nearby lines (chance of OVER)</h4><div>' + "".join(
        f'<span class="chip {"acc" if abs(L - r["line"]) < 1e-9 else ""}">{L:g}: {po:.0%}</span>' for L, po in r["ladder"]) \
        + '</div><div class="sub" style="margin-top:6px">Break-even per leg: ' + " · ".join(
            f'{_e(k)} {v_:.1%} {"✅" if r["prob"] >= v_ else "❌"}' for k, v_ in BREAK_EVEN.items()) \
        + (f' · push chance {r["push"]:.0%}' if r.get("push", 0) > 0.005 else "") + "</div></div>"
    why = f'<div class="card">{_reason_list(r["reasons"], r["pick"])}</div>'
    bt = ""
    if r.get("backtest"):
        b = r["backtest"]
        bt = (f'<div class="card"><h4>Backtest — his last {b["n"]} games</h4><div class="row">'
              + _tile("Calls right", _pct(b["right"])) + _tile("Confident calls", f'{_pct(b["conf_right"])} ({b["conf_n"]})')
              + _tile("Avg miss", f'{b["miss"]:.1f}') + '</div><div class="sub">Graded against stand-in lines '
              '(old Underdog lines aren\'t free), so treat it as a rough check.</div></div>')
    return f'<div class="se">{head}{v}{warns}{tiles}</div>{chart}{_market_card(r)}{adj_tbl}{why}{ladder}{bt}</div>'


def _books_line(g, hn, an):
    b = g.get("books")
    if not b:
        return ('<div class="sub" style="margin-top:4px">Lines: ESPN\'s one sportsbook'
                + ("" if odds_key() else " · add a free Odds API key in Settings to compare ~10 books") + "</div>")
    bits = [f'consensus of {b["n_books"]} sportsbooks' + (" (sharp books count extra)" if (b.get("sharp") or {}).get("books") else "")]
    sh = b.get("sharp") or {}
    if sh.get("books") and not np.isnan(sh.get("home_spread", np.nan)):
        bits.append(f'sharp books ({", ".join(sh["books"][:3])}): {hn} {sh["home_spread"]:+g}')
        rec = sh.get("rec_spread", np.nan)
        if not np.isnan(rec) and abs(rec - sh["home_spread"]) >= 1.0:
            fav = hn if sh["home_spread"] < rec else an
            bits.append(f'⚡ sharps lean {fav} ({abs(rec - sh["home_spread"]):.1f} pts off the public books)')
    for key, who in (("spread_home", hn), ("spread_away", an)):
        x = b["best"].get(key)
        if x and not np.isnan(x["point"]):
            bits.append(f'best {who} {x["point"]:+g} ({x["price"]:+.0f}) at {x["book"]}')
    return f'<div class="sub" style="margin-top:4px">Lines: {_e(" · ".join(bits))}</div>'


def _market_card(r):
    mk = r.get("market")
    if not mk:
        tip = "" if odds_key() else " Add a free Odds API key in Settings to compare against sportsbooks."
        return (f'<div class="card"><h4>Market check</h4><div class="sub">No sportsbook or PrizePicks line found '
                f'for this prop — the chance is the model alone.{tip}</div></div>')
    mo = r.get("model_p_over", 0.5)
    pick_p = (lambda p: p if r["pick"] == "OVER" else 1 - p)
    rows = [("Model alone", f'{pick_p(mo):.0%} {r["pick"]}'),
            (f'{mk["source"]} (vig removed)', f'{pick_p(mk["p_over"]):.0%} {r["pick"]}'),
            (f'Final (markets get {mk["w"]:.0%} of the vote)', f'<b>{r["prob"]:.0%} {r["pick"]}</b>')]
    chips = ""
    for b in mk.get("books", [])[:8]:
        chips += (f'<span class="chip{" acc" if b.get("w", 1) >= 2 else ""}">{"⚡ " if b.get("w", 1) >= 2 else ""}'
                  f'{_e(b["book"])} {b["point"]:g} · O {b["over"]:+.0f} / U {b["under"]:+.0f}</span>')
    if mk.get("pp_line") is not None:
        chips += f'<span class="chip acc">PrizePicks {mk["pp_line"]:g}</span>'
    soft = ""
    if mk["n_books"]:
        gap = mk["mu"] - r["line"]
        if abs(gap) >= max(0.75, 0.04 * abs(r["line"])):
            soft = (f'<div class="banner {"blue"}">Underdog\'s {r["line"]:g} is {abs(gap):.1f} '
                    f'{"below" if gap > 0 else "above"} where the sportsbooks put the middle ({mk["mu"]:.1f}) '
                    f'— that favors the {"OVER" if gap > 0 else "UNDER"}.</div>')
    return ('<div class="card"><h4>Market check</h4><table>' + "".join(
        f'<tr><td>{_e(a)}</td><td style="text-align:right">{b}</td></tr>' for a, b in rows) + "</table>"
        + (f'<div style="margin-top:6px">{chips}</div>' if chips else "") + soft + "</div>")


def render_game(ga, sport):
    if not ga:
        return ""
    g, m = ga["game"], ga["model"]
    hn, an = ga["home"], ga["away"]
    ph = m["p_home_win"]
    head = (f'<div class="se"><div class="card"><h3>{_e(g["away"]["name"])} @ {_e(g["home"]["name"])}</h3>'
            f'<div class="sub">{_e(sport)} · {_e(g.get("venue") or "")}{" · neutral site" if g["neutral"] else ""}</div>'
            + _books_line(g, hn, an) +
            f'<div class="row" style="margin-top:8px">'
            + _tile(f"{an} model", f'{m["away_pts"]:.1f}') + _tile(f"{hn} model", f'{m["home_pts"]:.1f}')
            + _tile("Total", f'{m["total"]:.1f}') + _tile("Margin (blend)", f'{hn} {m["margin_blend"]:+.1f}') + "</div>"
            f'<div style="margin-top:10px;display:flex;height:26px;border-radius:13px;overflow:hidden;font-size:12px;font-weight:700;color:#fff">'
            f'<div style="width:{(1 - ph) * 100:.0f}%;background:#6b7280;display:flex;align-items:center;padding-left:8px">{_e(an)} {1 - ph:.0%}</div>'
            f'<div style="width:{ph * 100:.0f}%;background:var(--se-accent);display:flex;align-items:center;justify-content:flex-end;padding-right:8px">{_e(hn)} {ph:.0%}</div>'
            f'</div></div>')
    bets = '<div class="card"><h4>Bets</h4><table><tr><th>Market</th><th>Pick</th><th>Chance</th><th>Why</th></tr>' + "".join(
        f'<tr><td>{_e(b["market"])}</td><td><b>{_e(b["label"])}</b> {"✅" if b["ok"] else ""}</td>'
        f'<td class="{"good" if b["ok"] else ""}">{b["prob"]:.0%}</td><td class="sub">{_e(b["why"])}</td></tr>'
        for b in ga["bets"]) + "</table>" + ("" if ga["bets"] else '<div class="sub">No lines posted yet.</div>')
    best = [b for b in ga["bets"] if b["ok"]]
    if best:
        b = max(best, key=lambda x: x["prob"])
        bets += f'<div class="verdict v-lean"><div class="big">{_e(b["label"])}</div><div>{_e(b["market"])} · {b["prob"]:.0%}</div></div>'
    else:
        bets += '<div class="verdict v-pass"><div class="big">Pass</div><div>No bet clears the bar here.</div></div>'
    bets += "</div>"
    groups = {}
    for tag, t in ga["reasons"]:
        groups.setdefault(tag, []).append(t)
    why = '<div class="card"><h4>Why</h4>'
    for tag in [hn, an, "OVER", "UNDER", "•"]:
        if tag in groups:
            title = "Other context" if tag == "•" else f"Points to {tag}"
            cls = "info" if tag == "•" else "acc"
            why += f'<div style="margin-top:6px"><b class="{cls}">{_e(title)}</b><ul class="why">' + "".join(
                f"<li>{_e(t)}</li>" for t in groups[tag]) + "</ul></div>"
    why += "</div>"
    return head + bets + why + "</div>"


def render_table(df, title=""):
    if df is None or len(df) == 0:
        return f'<div class="se"><div class="card sub">{_e(title or "Nothing to show")}</div></div>'
    cols = list(df.columns)
    rows = "".join("<tr>" + "".join(
        f'<td>{_e(v) if not str(v).endswith("★") else "<b class=good>" + _e(v) + "</b>"}</td>' for v in r) + "</tr>"
        for r in df.astype(str).values)
    return (f'<div class="se"><div class="card"><h4>{_e(title)}</h4><div style="overflow-x:auto"><table><tr>'
            + "".join(f"<th>{_e(c)}</th>" for c in cols) + f"</tr>{rows}</table></div></div></div>")


def _entries_html(df, top=3):
    if df is None or len(df) == 0:
        return ""
    h = '<div class="card"><h4>Best Underdog entries</h4>'
    for r in df.head(top).itertuples():
        stake = suggest_stake(r.kelly) if r[2] > 0 else None
        h += (f'<div style="padding:8px 0;border-bottom:1px solid var(--border-color-primary)">'
              f'<b>{_e(r.type)}</b> <span class="chip {"good" if r[2] > 0 else "bad"}">EV {r[2]:+.0%}</span>'
              f'<span class="chip">cashes {r[3]:.0%}</span>'
              + ('<span class="chip warn">same game</span>' if r[4] else "")
              + (f'<span class="chip acc">stake ${stake[0]:.2f}</span>' if stake else "")
              + f'<div class="sub">{_e(r.picks)}</div>'
              + "".join(f'<div class="sub">🔗 {_e(x)}</div>' for x in (r.links or [])) + "</div>")
    return h + "</div>"


def _start_ts(when):
    try:
        t = pd.Timestamp(when)
        return t.tz_localize("UTC") if t.tzinfo is None else t
    except Exception:  # noqa: BLE001
        return None


def _started(when):
    """True once a game's start time has passed (so its lines are gone)."""
    t = _start_ts(when) if when else None
    return bool(t is not None and t <= pd.Timestamp.now(tz="UTC"))


def _kick(when):
    t = _start_ts(when) if when else None
    if t is None:
        return ""
    return t.tz_convert("America/Chicago").strftime("%-I:%M %p CT")


# ----- day / night split: games starting before 4 PM Central are "day" games
SLOT_SPLIT_HOUR = 16
SLOTS = {"All games": None, "☀️ Day games (before 4 PM CT)": "day",
         "🌙 Night games (4 PM CT and later)": "night"}
SLOT_ICON = {"day": "☀️", "night": "🌙", "": ""}


def _slot(when):
    """'day' (starts before 4 PM CT), 'night', or '' if the start time isn't known."""
    t = _start_ts(when) if when else None
    if t is None:
        return ""
    return "day" if t.tz_convert("America/Chicago").hour < SLOT_SPLIT_HOUR else "night"


def _item_start(x):
    """Start time of a prop result, a game pick or a slip leg."""
    if isinstance(x, dict) and "ga" in x:
        return x["ga"]["game"].get("date")
    return x.get("game_start")


def _slot_rank(x):
    return {"day": 0, "night": 1}.get(_slot(_item_start(x)), 2)


def _short_kick(when):
    t = _start_ts(when) if when else None
    return t.tz_convert("America/Chicago").strftime("%-I:%M %p") if t is not None else ""


def _prop_teams(r):
    return {str(r.get("my_team") or "").upper()} - {""}


def _game_teams(x):
    return {str(x["ga"]["home"]).upper(), str(x["ga"]["away"]).upper()}


def _matchup_html(r):
    """'MEM vs BOS · 7:30 PM CT' (or @ for road games), plus a 'started' tag."""
    me, opp = str(r.get("my_team") or "").upper(), str(r.get("opponent") or "").upper()
    if not me:
        return ""
    vs = f'{_e(me)} {"vs" if r.get("home") else "@"} {_e(opp)}' if opp and opp != "NONE" else _e(me)
    k = _kick(r.get("game_start"))
    tag = ' <span class="chip warn">🔴 started</span>' if _started(r.get("game_start")) else ""
    return f' <span class="chip">{vs}{" · " + k if k else ""}</span>{tag}'


def filter_best(b, teams=None, hide_started=True, slot=None):
    """Keep only picks for the chosen teams (and day/night window), and drop games that already
    started. A pick with no known start time is kept in both windows."""
    if not b:
        return b
    teams = {str(t).upper() for t in (teams or []) if t}
    slot = SLOTS.get(slot, slot)

    def in_slot(when):
        return not slot or _slot(when) in (slot, "")

    def keep_prop(r):
        if hide_started and _started(r.get("game_start")):
            return False
        if not in_slot(r.get("game_start")):
            return False
        return not teams or bool(_prop_teams(r) & teams)

    def keep_game(x):
        if hide_started and _started(x["ga"]["game"].get("date")):
            return False
        if not in_slot(x["ga"]["game"].get("date")):
            return False
        return not teams or bool(_game_teams(x) & teams)
    out = dict(b)
    out["props"] = [r for r in b["props"] if keep_prop(r)]
    out["near_props"] = [r for r in b.get("near_props", []) if keep_prop(r)]
    out["team"] = [x for x in b["team"] if keep_game(x)]
    out["near_team"] = [x for x in b.get("near_team", []) if keep_game(x)]
    out["stacks"] = [st_ for st_ in b.get("stacks", []) if keep_prop(st_["a"]) and keep_prop(st_["b"])]
    out["middles"] = [md for md in b.get("middles", []) if keep_prop(md["r"])]
    out["hidden"] = (len(b["props"]) - len(out["props"])) + (len(b["team"]) - len(out["team"]))
    return out


def best_teams(b):
    """Every team in a Best bets run, for the filter."""
    if not b:
        return []
    t = set()
    for r in b["props"] + b.get("near_props", []):
        t |= _prop_teams(r)
    for x in b["team"] + b.get("near_team", []):
        t |= _game_teams(x)
    return sorted(t)


def _edge_chips(r):
    c = ""
    if r.get("cat_off"):
        c += f'<span class="chip warn">⛔ {_e(r["cat_off"])}</span>'

    sh = r.get("shop")
    if sh:
        c += (f'<span class="chip good">🛒 Better on {_e(sh["site"])}: {_e(r["pick"])} {sh["line"]:g} '
              f'({sh["prob"]:.0%})</span>')
    t = r.get("timing") or {}
    if t.get("new"):
        c += f'<span class="chip acc">🆕 new line ({_e(t["first_seen"])})</span>'
    if t and abs(t.get("line_now", 0) - t.get("first_line", 0)) > 1e-9:
        c += f'<span class="chip warn">↕ moved {t["first_line"]:g}→{t["line_now"]:g}</span>'
    if r.get("stale"):
        c += '<span class="chip good">⚡ news since the line was posted</span>'
    st = r.get("steady")
    if st is not None and st >= 0.8:
        c += f'<span class="chip">🧱 steady minutes</span>'
    elif st is not None and st < 0.6:
        c += f'<span class="chip warn">🎢 shaky minutes</span>'
    return c


def _stacks_html(stacks):
    if not stacks:
        return ""
    h = ('<div class="card"><h4>🔗 Stacks — legs that win together</h4><div class="sub">Same game, linked results: '
         'when one hits, the other usually does too. Underdog pays them as if they were unrelated, '
         'so pairing them is an edge — but they also lose together.</div><table>')
    for st_ in stacks[:6]:
        a, b_ = st_["a"], st_["b"]
        h += (f'<tr><td><b>{_e(a["player"])}</b> {_e(a["pick"])} {a["line"]:g} {_e(a["stat"])} + '
              f'<b>{_e(b_["player"])}</b> {_e(b_["pick"])} {b_["line"]:g} {_e(b_["stat"])}</td>'
              f'<td class="good">both {st_["both"]:.0%}</td>'
              f'<td class="sub">{st_["lift"] * 100:+.1f} pts vs unrelated</td></tr>')
    return h + "</table></div>"


def _middles_html(middles):
    if not middles:
        return ""
    h = ('<div class="card"><h4>🎯 Middles — Underdog and PrizePicks disagree</h4><div class="sub">Take the OVER on '
         'the lower line and the UNDER on the higher one (in separate entries). If the result lands in between, '
         'both win; otherwise one wins and one loses.</div><table>')
    for md in middles:
        r = md["r"]
        h += (f'<tr><td><b>{_e(r["player"])}</b> {_e(r["stat"])}: OVER {md["lo"]:g} on {_e(md["over_site"])} + '
              f'UNDER {md["hi"]:g} on {_e(md["under_site"])}</td><td class="good">both win {md["p_mid"]:.0%}</td></tr>')
    return h + "</table></div>"


def save_last_best():
    """Keep the latest Best bets run on disk so a page refresh (or a restart) doesn't lose it."""
    import pickle
    try:
        data = {"saved": pd.Timestamp.now(tz="America/Chicago").isoformat(), "best": _LAST.get("best"),
                "entries": _LAST.get("entries")}
        path = os.path.join(data_dir(), "last_best.pkl")
        with open(path + ".tmp", "wb") as f:
            pickle.dump(data, f)
        os.replace(path + ".tmp", path)
        _mark_dirty()                    # hosted: goes to the private dataset too
    except Exception as err:  # noqa: BLE001
        print(f"(couldn't keep the results for refresh: {err})")


def load_last_best(max_hours=18):
    """Bring back the latest Best bets run (if it's from the last `max_hours`)."""
    import pickle
    if _LAST.get("best"):
        return _LAST.get("best_saved")
    path = os.path.join(data_dir(), "last_best.pkl")
    try:
        with open(path, "rb") as f:
            data = pickle.load(f)
        saved = pd.Timestamp(data["saved"])
        if pd.Timestamp.now(tz="America/Chicago") - saved > pd.Timedelta(hours=max_hours) or not data.get("best"):
            return None
        _LAST["best"], _LAST["entries"], _LAST["best_saved"] = data["best"], data.get("entries"), saved
        return saved
    except Exception:  # noqa: BLE001
        return None


def _slot_header(sl):
    name = {"day": "☀️ Day games — before 4 PM CT", "night": "🌙 Night games — 4 PM CT and later"}.get(
        sl, "Start time not known")
    return (f'<div class="section" style="margin:12px 0 2px;font-size:1.02em">{name}</div>')


def render_best(b, sort_by="Chance (highest first)", teams=None, hide_started=True, slot=None):
    if not b:
        return ""
    b = filter_best(b, teams, hide_started, slot)
    # day games first, then night — your sort order inside each
    b = dict(b, props=sorted(sort_props(b["props"], sort_by), key=_slot_rank))
    be = BREAK_EVEN["2-pick power"]
    warn = loss_limit_warning()
    h = '<div class="se">' + (f'<div class="banner red">{_e(warn)}</div>' if warn else "")
    try:
        tw = tilt_warning()
    except Exception:  # noqa: BLE001
        tw = ""
    if tw:
        h += f'<div class="banner amber">{_e(tw)}</div>'
    sc0 = b.get("scan") or {}
    n_slot = {k: sum(_slot(_item_start(x)) == k for x in list(b["props"]) + list(b["team"])) for k in ("day", "night")}
    h += ('<div class="row">' + _tile("Props ⭐", len(b["props"])) + _tile("Game picks ⭐", len(b["team"]))
          + (_tile("☀️ Day / 🌙 Night", f'{n_slot["day"]} / {n_slot["night"]}') if any(n_slot.values()) else "")
          + _tile("Props checked", sc0.get("props_checked", "—"))
          + (_tile("Sportsbook credits", sc0["credits_left"]) if sc0.get("credits_left") is not None else "")
          + (_tile("Bankroll", f"${bankroll_now():,.0f}") if bankroll_now() > 0 else "") + "</div>")
    if b.get("hidden"):
        why_h = []
        if teams:
            why_h.append("not on the teams you picked")
        if hide_started:
            why_h.append("games already started")
        if SLOTS.get(slot, slot):
            why_h.append("outside the " + ("day" if SLOTS.get(slot, slot) == "day" else "night") + " window")
        h += (f'<div class="banner blue">Hiding {b["hidden"]} pick(s) — {" or ".join(why_h)}. '
              'Change the filter above the results to see them.</div>')
    h += ('<div class="sub" style="margin:4px 2px">How to read it: the green % is the chance the pick wins; '
          f'anything above {be:.1%} beats a 2-pick power entry. ▲ lines are the strongest reasons for it.</div>')
    if b["props"]:
        h += f'<div class="card"><h4>Player props</h4><div class="sub">Sorted by {_e(sort_by.lower())}</div>'
        last_slot = None
        for rank, r in enumerate(b["props"], 1):
            sl = _slot(r.get("game_start"))
            if sl != last_slot and n_slot["day"] and n_slot["night"]:
                h += _slot_header(sl)
            last_slot = sl
            sup = _supporting(r["reasons"], r["pick"], 3)
            h += (f'<div style="padding:10px 0;border-bottom:1px solid var(--border-color-primary)">'
                  f'<b class="acc">#{rank}</b> <b>{_e(r["player"])}</b> <span class="sub">{_e(r["sport"])}</span>'
                  f'{_matchup_html(r)}<br>'
                  f'<span class="chip acc">{_e(r["pick"])} {r["line"]:g} {_e(r["stat"])}</span>'
                  f'<span class="chip good"><b>{r["prob"]:.1%} chance</b></span>'
                  f'<span class="chip">+{(r["prob"] - be) * 100:.1f} pts over break-even</span>'
                  + (f'<span class="chip">📈 {_e(r["market"]["source"])}</span>' if r.get("market") else "")
                  + f'<span class="chip">proj {r["projection"]:.1f}</span>'
                  f'<span class="chip">{r["agree"]} for / {r["against"]} against</span>'
                  + (f'<span class="chip warn">{_e(r["status"])}</span>' if r["status"] else "")
                  + (f'<span class="chip acc">×{r["mult"]:.2f} payout → counts as {r.get("eff_prob", r["prob"]):.0%}</span>'
                     if abs(r.get("mult", 1) - 1) > 0.001 else "")
                  + _edge_chips(r)
                  + '<ul class="why">' + "".join(f'<li><span class="mark good">▲</span>{_e(t)}</li>' for t in sup)
                  + "</ul></div>")
        h += "</div>"
    else:
        h += '<div class="card"><h4>Player props</h4><div class="sub">Nothing clears the bar today. Passing is a fine result.</div></div>'
    if b["team"]:
        h += '<div class="card"><h4>Game picks</h4><div class="sub">Sorted by chance, highest first</div>'
        last_slot = None
        for rank, x in enumerate(sorted(b["team"], key=lambda x: (_slot_rank(x), -x["bet"]["prob"])), 1):
            sl = _slot(_item_start(x))
            if sl != last_slot and n_slot["day"] and n_slot["night"]:
                h += _slot_header(sl)
            last_slot = sl
            ga, bet = x["ga"], x["bet"]
            sup = _supporting(ga["reasons"], bet["pick"], 3)
            h += (f'<div style="padding:10px 0;border-bottom:1px solid var(--border-color-primary)">'
                  f'<span class="sub">{_e(x["sport"])} · {_e(ga["away"])} @ {_e(ga["home"])}'
                  f'{" · " + _kick(ga["game"].get("date")) if _kick(ga["game"].get("date")) else ""}</span>'
                  + (' <span class="chip warn">🔴 started</span>' if _started(ga["game"].get("date")) else "")
                  + '<br>'
                  f'<b class="acc">#{rank}</b> <b>{_e(bet["label"])}</b> <span class="chip">{_e(bet["market"])}</span>'
                  f'<span class="chip good"><b>{bet["prob"]:.1%} chance</b></span><div class="sub">{_e(bet["why"])}</div>'
                  + (f'<div class="sub">🧪 {_e(bet["bt"])}</div>' if bet.get("bt") else "")
                  + '<ul class="why">' + "".join(f'<li><span class="mark good">▲</span>{_e(t)}</li>' for t in sup)
                  + "</ul></div>")
        h += "</div>"
    if len(b["props"]) >= 2:
        h += _entries_html(_LAST.get("entries"))
    h += _stacks_html(b.get("stacks")) + _middles_html(b.get("middles"))
    near = b.get("near_props", [])[:8]
    tnear = b.get("near_team", [])[:6]
    if near or tnear:
        h += '<div class="card"><h4>Close calls — just missed</h4><table>'
        for r in near:
            h += (f'<tr><td><b>{_e(r["player"])}</b> <span class="sub">{_e(str(r.get("my_team") or ""))}</span> '
                  f'{_e(r["pick"])} {r["line"]:g} {_e(r["stat"])}</td>'
                  f'<td class="warn">{r["prob"]:.0%}</td><td class="sub">{_e(r["why_not"])}</td></tr>')
        for x in tnear:
            h += (f'<tr><td><b>{_e(x["bet"]["label"])}</b> <span class="sub">{_e(x["ga"]["away"])} @ '
                  f'{_e(x["ga"]["home"])}</span></td><td class="warn">{x["bet"]["prob"]:.0%}</td>'
                  f'<td class="sub">{_e(x["why_not"])}</td></tr>')
        h += "</table></div>"
    sc = b.get("scan")
    if sc:
        rows_ = "".join(f'<tr><td>{_e(sp)}</td><td>{i_["games"]} games'
                        + (f' · <span class="warn">{i_["no_lines"]} without lines</span>' if i_["no_lines"] else "")
                        + (f' · <span class="sub">{_e(i_["note"])}</span>' if i_["note"] else "") + "</td></tr>"
                        for sp, i_ in sc["sports"].items())
        board = {"loaded": f'loaded — {sc["board_lines"]} lines for {sc["date"]}', "blocked": "couldn\'t load (paste lines instead)",
                 "not used": "not used"}[sc["board"]]
        h += (f'<div class="card"><h4>What was scanned</h4><table>{rows_}'
              f'<tr><td>Underdog board</td><td>{board}</td></tr>'
              f'<tr><td>Props checked</td><td>{sc["props_checked"]} of {sc["props_available"]}</td></tr>'
              f'<tr><td>Bar</td><td>{_e(sc["strictness"])} — props {sc["prop_bar"]:.1%}+</td></tr></table>'
              + "".join(f'<div class="banner amber" style="font-weight:500">{_e(t)}</div>' for t in sc.get("tips", []))
              + (f'<details><summary>Skipped ({len(b["skipped"])})</summary><ul class="why">'
                 + "".join(f"<li>{_e(x)}</li>" for x in b["skipped"][:20]) + "</ul></details>" if b.get("skipped") else "")
              + "</div>")
    h += ('<div class="sub">These are model leans, not sure things. Check injury news right before you bet. '
          "Recommendations are saved as the model's picks so My picks can grade them.</div></div>")
    return h


def render_ladder(res, changes=None):
    """The slips as cards (smart 3-pick slips or the 2-6 ladder), how spread out they are, warnings."""
    if not res:
        return ""
    h = '<div class="se">'
    if changes:
        h += '<div class="card"><h4>🔁 Re-checked before games' + (f' · {_e(res.get("built", ""))}' if res.get("built") else "") \
             + '</h4><ul class="why">' + "".join(
                 f'<li class="{lv if lv != "•" else ""}">{_e(t)}</li>' for lv, t in changes) + "</ul>"
        if res.get("had_saved"):
            h += ('<div class="sub">You saved slips earlier. If you haven\'t placed them on Underdog yet, save these '
                  'instead — they replace the earlier ones in My picks.</div>')
        h += "</div>"
    for t in res.get("notes", []):
        h += f'<div class="banner blue" style="font-weight:500">{_e(t)}</div>'
    if not res.get("slips"):
        return h + "</div>"
    if res.get("repeats"):
        h += ('<div class="banner amber">⚠️ Repeats: ' + _e("; ".join(f"{t} is in {c} slips" for t, c in res["repeats"]))
              + ". If that pick misses, every slip it's in loses. Tick a few more bets from other games to "
                "avoid it.</div>")
    for s in res["slips"]:
        good = s["ev"] > 0
        h += (f'<div class="card"><h4>{"🎰" if s.get("lottery") else "🎟️"} {s["n"]}-pick slip'
              + (f' · lottery (${LOTTERY_STAKE:g})' if s.get("lottery") else "") + '</h4>'
              f'<span class="chip good"><b>all hit {s["p_all"]:.0%}</b></span>'
              + (f'<span class="chip">miss by one {s["miss1"]:.0%}</span>' if s["n"] >= 3 and s.get("miss1") is not None else "")
              + f'<span class="chip">{s["games"]} game{"s" if s["games"] != 1 else ""}</span>'
              f'<span class="chip {"good" if good else "bad"}">at {s["pay"]:g}x: EV {s["ev"]:+.0%}</span>'
              + (f'<span class="chip acc">stake ${s["stake"][0]:.2f}</span>' if s.get("stake") else "")
              + f'<div class="sub">Worth it if Underdog pays more than <b>{s["fair"]:.1f}x</b> '
              f'(standard power pays {POWER_PAYOUTS.get(s["n"], 0):g}x — Champions/boosted payouts differ).</div>'
              '<table>')
        new = set(s.get("new_keys") or [])
        for l in s["legs"]:
            tag = ' <span class="chip acc">NEW</span>' if _leg_key(l) in new else ""
            k = _kick(l.get("game_start"))
            h += (f'<tr><td><b>{_e(_leg_text(l))}</b>{tag}<div class="sub">{_e(l["sport"])} · {_e(_leg_game(l))}'
                  f'{" · " + k if k else ""}{" · ⚠️ " + _e(l["status"]) if l.get("status") else ""}</div></td>'
                  f'<td class="{"good" if float(l["prob"]) >= BREAK_EVEN["2-pick power"] else "warn"}">'
                  f'{float(l["prob"]):.0%}</td></tr>')
        h += "</table>"
        h += "".join(f'<div class="sub">🔗 Stack (helps each other): {_e(x)}</div>' for x in s["stacks"])
        h += "".join(f'<div class="sub warn">↔ {_e(x)}</div>' for x in s["loosened"])
        h += "</div>"
    games = res.get("games") or []
    if games:
        h += ('<div class="card"><h4>How spread out your slips are</h4><table><tr><th>Game</th><th>Slips</th></tr>'
              + "".join(f'<tr><td>{_e(g)}</td><td class="{"warn" if c > res["game_cap"] else ""}">{c}</td></tr>'
                        for g, c in games)
              + (f'</table><div class="sub">Rule: each pick, player, team and game is in ONE slip (the $1 lottery '
                 "aside), so one bad game sinks one slip at most. Two legs from one game only go together when they "
                 "help each other.</div></div>" if res.get("plan") == "smart" else
                 f'</table><div class="sub">Rule: a game shows up in at most {res["game_cap"]} slips, so one bad game '
                 "can't sink the night. Two legs from one game only go together when they help each other.</div></div>"))
    return h + "</div>"


def render_slate():
    legs = _LAST.get("slate") or []
    if not legs:
        return ""
    h = '<div class="se"><div class="card"><h4>Your picks, ranked</h4><table><tr><th>Pick</th><th>Chance</th><th>Proj</th><th></th></tr>'
    for l in sorted(legs, key=lambda x: x["prob"], reverse=True):
        ok = l["prob"] >= BREAK_EVEN["2-pick power"]
        h += (f'<tr><td><b>{_e(l["player"])}</b> {_e(l["pick"])} {l["line"]:g} {_e(l["stat"])}</td>'
              f'<td class="{"good" if ok else "bad"}">{l["prob"]:.0%}</td><td>{l["projection"]:.1f}</td>'
              f'<td>{"⚠️ " + _e(l["status"]) if l["status"] else ""}</td></tr>')
    h += "</table></div>" + _entries_html(_LAST.get("entries"))
    ec = _LAST.get("entry_check")
    if ec and ec["n"] == len(legs):
        h += (f'<div class="card"><h4>Your full {ec["n"]}-leg entry</h4><div class="row">'
              + _tile("All hit", f'{ec["p_all"]:.1%}') + (_tile("Miss by one", f'{ec["miss1"]:.0%}') if ec["miss1"] is not None else "")
              + _tile("Needs to pay", f'{ec["fair"]:.1f}x+')
              + (_tile("At payout", f'{ec["pay"]:g}x', "good" if ec["pay"] and ec["pay"] > ec["fair"] else "bad") if ec["pay"] else "")
              + "</div>" + "".join(f'<div class="sub">🔗 {_e(x)}</div>' for x in ec.get("links", []))
              + (f'<div class="sub">Linked legs change the all-hit chance from {ec["p_indep"]:.1%} (if independent) '
                 f'to {ec["p_all"]:.1%}.</div>' if ec.get("links") else "")
              + "</div>")
    return h + "</div>"


def _bankroll_svg():
    ents = load_entries()
    done = ents[ents["status"].isin(["WON", "LOST", "PARTIAL", "REFUND"])].copy() if len(ents) else ents
    if len(done) < 2:
        return ""
    done["p"] = pd.to_numeric(done["profit"], errors="coerce").fillna(0)
    done = done.sort_values(["game_date", "entry_id"])
    start = float(get_settings().get("bankroll") or 0)
    ys = list(start + done["p"].cumsum())
    ys = [start] + ys
    W, H, pad = 320, 120, 10
    lo, hi = min(ys), max(ys)
    span = (hi - lo) or 1
    pts = " ".join(f"{pad + i_ * (W - 2 * pad) / (len(ys) - 1):.1f},{H - pad - (y - lo) / span * (H - 2 * pad):.1f}"
                   for i_, y in enumerate(ys))
    col = "#16a34a" if ys[-1] >= ys[0] else "#dc2626"
    return (f'<div class="card"><h4>{"Bankroll" if start else "Profit"} over your entries</h4>'
            f'<svg viewBox="0 0 {W} {H}" width="100%" style="max-width:520px">'
            f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5"/></svg>'
            f'<div class="sub">{"$" + format(ys[0], ",.0f") + " → $" + format(ys[-1], ",.0f") if start else f"{ys[-1]:+.2f}"}</div></div>')


def render_tracker():
    df = load_picks()
    if df.empty:
        return '<div class="se"><div class="card sub">No picks saved yet. Analyze a pick or run Best bets, then save.</div></div>'
    g = df[df["result"].isin(["WIN", "LOSS"])].copy()
    # older versions saved the same model bet again whenever its line moved — count it once
    g = pd.concat([g[g["source"] != "model"],
                   g[g["source"] == "model"].drop_duplicates(["kind", "player", "stat", "pick", "game_date"])])
    mine = g[g["source"] != "model"]           # the headline numbers are YOUR bets only
    w = int((mine["result"] == "WIN").sum())
    rate = w / len(mine) if len(mine) else None
    ents = load_entries()
    done = ents[ents["status"].isin(["WON", "LOST", "PARTIAL", "REFUND"])] if len(ents) else ents
    stake = pd.to_numeric(done["stake"], errors="coerce").fillna(0).sum() if len(done) else 0
    prof = pd.to_numeric(done["profit"], errors="coerce").fillna(0).sum() if len(done) else 0
    need = BREAK_EVEN["2-pick power"]
    h = '<div class="se">'
    warn = loss_limit_warning()
    if warn:
        h += f'<div class="banner red">{_e(warn)}</div>'
    try:
        for w_ in exposure_warnings() + ([tilt_warning()] if tilt_warning() else []):
            h += f'<div class="banner amber">{_e(w_)}</div>'
    except Exception:  # noqa: BLE001
        pass
    h += ('<div class="row">' + _tile("Your record", f"{w}-{len(mine) - w}")
          + _tile("Hit rate", _pct(rate), "good" if rate and rate >= need else "bad" if rate is not None else "")
          + _tile("Pending", int(((df["result"].astype(str).str.strip() == "") & (df["source"] != "model")).sum()))
          + _tile("Profit", f"${prof:+,.2f}", "good" if prof > 0 else "bad" if prof < 0 else "")
          + _tile("ROI", f"{prof / stake:+.0%}" if stake else "—", "good" if prof > 0 else "bad" if prof < 0 else "")
          + (_tile("Bankroll", f"${bankroll_now():,.0f}") if bankroll_now() > 0 else "") + "</div>")
    if len(g) and len(g) < 100 and False:
        h += f'<div class="banner amber">Only {len(g)} graded — under ~100 picks, records are mostly luck either way.</div>'
    h += _bankroll_svg()

    def table(title, rows_):
        if not rows_:
            return ""
        return (f'<div class="card"><h4>{_e(title)}</h4><table><tr><th></th><th>Record</th><th>Hit</th></tr>'
                + "".join(f'<tr><td>{_e(a)}</td><td>{b_}</td><td class="{c}">{d}</td></tr>' for a, b_, c, d in rows_)
                + "</table></div>")

    def rr(label, grp, nd):
        ww, ll = int((grp["result"] == "WIN").sum()), int((grp["result"] == "LOSS").sum())
        if ww + ll == 0:
            return None
        r_ = ww / (ww + ll)
        return (label, f"{ww}-{ll}", ("good" if r_ >= nd else "bad") if nd else "", f"{r_:.0%}")
    if len(g):
        _pr, _tm = g["kind"] == "prop", g["kind"] == "team"
        _me, _mo = g["source"] == "me", g["source"] == "model"
        h += table("Who picked it", [x for x in (rr("Your props", g[_me & _pr], need),
                                                 rr("Your game picks", g[_me & _tm], BREAK_EVEN_110),
                                                 rr("Model's daily props", g[_mo & _pr], need),
                                                 rr("Model's daily game picks", g[_mo & _tm], BREAK_EVEN_110)) if x])
        h += table("Props vs game picks", [x for x in (
            [rr("Player props", g[g["kind"] == "prop"], need)]
            + [rr(f"Game {m_.lower()}", g[(g["kind"] == "team") & (g["stat"] == m_)], 0.524) for m_ in ("SPREAD", "TOTAL", "ML")]) if x])
        h += table("By sport", [x for sp, grp in g.groupby("sport") if (x := rr(sp, grp, need))])
        props = g[g["kind"] == "prop"]
        if len(props):
            h += table("By stat", [x for st, grp in sorted(props.groupby("stat"), key=lambda kv: -len(kv[1]))[:10]
                                   if (x := rr(st, grp, need))])
            h += table("Over vs under", [x for pk, grp in props.groupby("pick") if (x := rr(pk, grp, need))])
        g["p"] = pd.to_numeric(g["prob"], errors="coerce")
        g["bucket"] = pd.cut(g["p"], [0, 0.55, 0.60, 0.65, 0.70, 1.0], labels=["<55%", "55-60%", "60-65%", "65-70%", "70%+"])
        h += _confidence_cards(g)
        fs = factor_stats(df)
        if len(fs):
            h += ('<div class="card"><h4>Which factors actually work</h4><div class="sub">Hit rate when the factor agreed '
                  'with your pick vs when it pointed the other way.</div><table><tr><th>Factor</th><th>Agreed</th><th>Against</th></tr>'
                  + "".join(f'<tr><td>{_e(r_.factor)}</td><td>{_pct(r_.agree_hit)} ({r_.agree_n})</td>'
                            f'<td>{_pct(r_.against_hit)} ({r_.against_n})</td></tr>' for r_ in fs.itertuples())
                  + "</table></div>")
    if len(ents):
        h += ('<div class="card"><h4>Underdog entries</h4><table><tr><th>#</th><th>Date</th><th>Entry</th><th>Stake</th><th>Result</th></tr>'
              + "".join(f'<tr><td>{_e(e.entry_id)}</td><td>{_e(e.game_date)}</td><td>{_e(e.n)}-leg {_e(e.type)} @ {_e(e.payout)}x</td>'
                        f'<td>${_e(e.stake)}</td><td class="{"good" if e.status == "WON" else "bad" if e.status == "LOST" else ""}">'
                        f'{_e(e.status)} {_e(e.profit)}</td></tr>' for e in ents.iloc[::-1].head(25).itertuples())
              + "</table></div>")
    h += _clv_html() + _shadow_html()
    h += f'<div class="sub">Confidence: props {CALIBRATION:.2f}, game picks {CALIBRATION_TEAM:.2f}</div></div>'
    return h


def clv_stats(df=None):
    df = load_picks() if df is None else df
    g = df[pd.to_numeric(df["clv"], errors="coerce").notna()].copy()
    if g.empty:
        return []
    g["c"] = pd.to_numeric(g["clv"], errors="coerce")
    out = []
    for label, grp in (("All picks", g), ("Player props", g[g["kind"] == "prop"]), ("Game picks", g[g["kind"] == "team"])):
        if len(grp):
            out.append((label, len(grp), float((grp["c"] > 0).mean()), float((grp["c"] < 0).mean()), float(grp["c"].mean())))
    return out


def _confidence_cards(g):
    """'Does confidence mean anything?' — props and game picks kept apart (mixed together, a pile of
    college moneylines made the props look broken), plus the props the app checked on its own
    (every line it graded, picked or not — the biggest, least cherry-picked sample)."""
    def card(title, sub_, note=""):
        rows = [(str(b_), f"said {grp['p'].mean():.0%}",
                 "good" if abs((grp["result"] == "WIN").mean() - grp["p"].mean()) < 0.08 else "warn",
                 f"hit {(grp['result'] == 'WIN').mean():.0%} ({len(grp)})")
                for b_, grp in sub_.groupby("bucket", observed=True)]
        if not rows:
            return ""
        return (f'<div class="card"><h4>{_e(title)}</h4>' + (f'<div class="sub">{_e(note)}</div>' if note else "")
                + '<table><tr><th>Bucket</th><th>Model said</th><th>Actually hit</th></tr>'
                + "".join(f'<tr><td>{a}</td><td>{b_}</td><td class="{c}">{d}</td></tr>' for a, b_, c, d in rows)
                + "</table></div>")
    out = card("Does confidence mean anything? — props", g[g["kind"] == "prop"], "Your saved props and the model's daily props.")
    gm = g[(g["kind"] == "team") & (g["stat"] != "ML")]
    out += card("Does confidence mean anything? — spreads & totals", gm, "A −110 bet needs 52.4% to break even.")
    try:
        ml = g[(g["kind"] == "team") & (g["stat"] == "ML")].copy()
        o = pd.to_numeric(ml["line"], errors="coerce")
        ml = ml[o.notna() & (o != 0)]
        if len(ml):
            o = pd.to_numeric(ml["line"], errors="coerce")
            pay = np.where(o > 0, o / 100, 100 / o.abs())
            won = (ml["result"] == "WIN").to_numpy()
            roi = float(np.where(won, pay, -1.0).mean())
            implied = float(np.where(o > 0, 100 / (o + 100), o.abs() / (o.abs() + 100)).mean())
            out += (f'<div class="card"><h4>Moneylines</h4><div class="sub">Judged by money, not hit rate — '
                    f'an underdog can win under half the time and still pay.</div><table>'
                    f'<tr><td>Record</td><td>{int(won.sum())}-{int((~won).sum())}</td></tr>'
                    f'<tr><td>Model said / books said / won</td><td>{ml["p"].mean():.0%} / {implied:.0%} / {won.mean():.0%}</td></tr>'
                    f'<tr><td>Return per $1</td><td class="{"good" if roi > 0 else "bad"}">{roi:+.1%}</td></tr></table></div>')
    except Exception:  # noqa: BLE001
        pass
    try:
        sh = load_graded_all()
        sh = sh[sh["result"].isin(["WIN", "LOSS"])].copy()
        if len(sh):
            sh["p"] = pd.to_numeric(sh["prob"], errors="coerce")
            sh["bucket"] = pd.cut(sh["p"], [0, 0.55, 0.60, 0.65, 0.70, 1.0],
                                  labels=["<55%", "55-60%", "60-65%", "65-70%", "70%+"])
            out += card("Does confidence mean anything? — every prop checked",
                        sh, "Every Underdog line the app checked and graded (scans and replays), picked or not.")
    except Exception:  # noqa: BLE001
        pass
    return out


def _clv_html():
    rows = clv_stats()
    if not rows:
        return ('<div class="card"><h4>Beat the closing line?</h4><div class="sub">Once graded picks have a '
                'closing line to compare (props: from Underdog lines the app saw later that day; games: ESPN\'s '
                'close), this shows how often you got a better number than the market settled on — the best early '
                'sign of a real edge.</div></div>')
    return ('<div class="card"><h4>Beat the closing line?</h4><table><tr><th></th><th>Picks</th><th>Better</th>'
            '<th>Worse</th><th>Avg</th></tr>' + "".join(
                f'<tr><td>{_e(a)}</td><td>{n}</td><td class="good">{b_:.0%}</td><td class="bad">{w:.0%}</td>'
                f'<td class="{"good" if m_ > 0 else "bad"}">{m_:+.2f}</td></tr>' for a, n, b_, w, m_ in rows)
            + '</table><div class="sub">Getting a better number than the close more than half the time usually '
              'means real skill, even before the win-loss record catches up.</div></div>')


def _shadow_html():
    sr = shadow_report()
    if not sr.get("graded"):
        return _replay_html() + (f'<div class="card"><h4>Props vs real Underdog lines</h4><div class="sub">Every prop Best bets checks '
                f'is saved and graded after the games ({sr.get("checked", 0)} saved so far, {sr.get("pending", 0)} waiting '
                'on games). This becomes a true backtest against real lines as it fills up — tap Grade on My picks '
                'after games finish.</div></div>')
    h = _replay_html() + ('<div class="card"><h4>Props vs real Underdog lines</h4><div class="row">'
         + _tile("Props graded", sr["graded"]) + _tile("Model\'s side hit", f'{sr["all"]:.1%}')
         + _tile("Waiting", sr["pending"]) + "</div><table><tr><th>If you only took…</th><th>Picks</th><th>Hit</th></tr>")
    be = BREAK_EVEN["2-pick power"]
    for label, n, rate in sr["cuts"]:
        h += (f'<tr><td>{_e(label)}</td><td>{n}</td><td class="{"good" if rate >= be else "bad"}">'
              f'{_pct(rate)}</td></tr>' if n else f'<tr><td>{_e(label)}</td><td>0</td><td>—</td></tr>')
    h += '</table><h4 style="margin-top:10px">Said vs actually hit</h4><table><tr><th>Bucket</th><th>Said</th><th>Hit</th><th>n</th></tr>'
    for b_, n, said, hit in sr["buckets"]:
        h += f'<tr><td>{_e(b_)}</td><td>{said:.0%}</td><td class="{"good" if abs(hit - said) < 0.06 else "warn"}">{hit:.0%}</td><td>{n}</td></tr>'
    h += "</table>"
    if sr.get("by_stat"):
        h += '<details><summary>By stat & side</summary><table>' + "".join(
            f'<tr><td>{_e(st)}</td><td>{n}</td><td>{r_:.0%}</td></tr>' for st, n, r_ in sr["by_stat"] + sr["by_side"]) \
            + "</table></details>"
    return h + "</div>"


def _replay_html():
    try:
        txt = replay_summary()
    except Exception:  # noqa: BLE001
        txt = "not run yet"
    return ('<div class="card"><h4>⏪ Replay — today\'s math on past lines</h4><div class="sub">Every day it re-runs '
            'the current model on the real Underdog lines it saved over the last 3 weeks, as if those games '
            'hadn\'t happened (only games before that day, plus the injury report, kickoff forecast and sportsbook '
            'odds the app saved THAT day — never today\'s; days before 2026-12-06 have none saved), then '
            'grades them. Nothing is fitted game by game, so it can\'t memorize the answers — it only feeds the '
            f'same slow learning as your real graded props. Free. <b>{_e(txt)}</b></div></div>')


def render_backtest(sm):
    if not sm:
        return ""
    h = (f'<div class="se"><div class="card"><h3>Real backtest — {_e(sm["sport"])}</h3>'
         f'<div class="sub">{_e(sm["from"])} to {_e(sm["to"])} · graded against the sportsbook\'s real closing lines · '
         f'{sm["with_lines"]} of {sm["games"]} games had lines · {_e(sm["strictness"])} bar · break-even 52.4% at -110</div></div>')
    for mk, v in sm["markets"].items():
        name = {"SPREAD": "Spread picks", "TOTAL": "Over/under picks", "ML": "Moneyline picks"}[mk]
        if not v["picks"]:
            h += f'<div class="card"><h4>{name}</h4><div class="sub">No picks cleared the bar.</div></div>'
            continue
        good = v["roi"] > 0
        h += (f'<div class="card"><h4>{name}</h4><div class="row">'
              + _tile("Record", f'{v["wins"]}-{v["losses"]}' + (f'-{v["pushes"]}' if v["pushes"] else ""))
              + _tile("Win %", f'{v["win_pct"]:.1%}', "good" if v["win_pct"] >= 0.524 or mk == "ML" and good else "bad")
              + _tile("Units", f'{v["units"]:+.1f}', "good" if good else "bad")
              + _tile("ROI", f'{v["roi"]:+.1%}', "good" if good else "bad") + "</div>"
              + f'<div class="sub" style="margin-top:6px">Model\'s side on every game: {_pct(v["all_games_win_pct"])} '
                f'of {v["all_games"]}'
              + (f' · line moved toward the pick {v["moved_with"]:.0%} of the time ({v["moved_n"]})' if v["moved_n"] else "")
              + "</div>")
        if sm["buckets"].get(mk):
            h += ('<table style="margin-top:8px"><tr><th>Model vs line gap</th><th>Games</th><th>Hit</th></tr>'
                  + "".join(f'<tr><td>{_e(b_)} pts</td><td>{n}</td><td class="{"good" if r_ >= 0.524 else "bad"}">'
                            f'{r_:.0%}</td></tr>' for b_, n, r_ in sm["buckets"][mk]) + "</table>")
        h += "</div>"
    h += ('<div class="sub">Injuries aren\'t in this replay (old injury reports aren\'t saved). A real edge shows up '
          'as win % above 52.4% on a few hundred picks — and bigger gaps hitting more often.</div></div>')
    return h


def render_pregame(rows):
    if not rows:
        return '<div class="se"><div class="card sub">No saved picks waiting on today\'s games.</div></div>'
    h = '<div class="se"><div class="card"><h4>Pre-game check</h4>'
    for r in rows:
        mark, cls = {"ok": ("✅", "good"), "warn": ("⚠️", "warn"), "bad": ("🚨", "bad")}[r["level"]]
        h += (f'<div style="padding:8px 0;border-bottom:1px solid var(--border-color-primary)">'
              f'<b class="{cls}">{mark}</b> <b>#{_e(r["id"])} {_e(r["label"])}</b>'
              + (f' <span class="chip">now {r["prob_now"]:.0%}</span>' if r.get("prob_now") is not None else "")
              + '<ul class="why">' + ("".join(f'<li class="{lv if lv != "•" else ""}">{_e(t)}</li>' for lv, t in r["flags"])
                                      or '<li class="sub">Nothing changed — still good.</li>') + "</ul></div>")
    return h + '</div><div class="sub">Run this about an hour before games — that\'s when late injury news lands.</div></div>'


def render_checks(checks):
    icon = {"ok": "✅", "warn": "⚠️", "fail": "❌"}
    h = '<div class="se"><div class="card"><h4>Data check</h4><table>'
    for name, lvl, msg, secs in checks:
        h += (f'<tr><td>{icon[lvl]}</td><td><b>{_e(name)}</b><div class="sub">{_e(msg)}</div></td>'
              f'<td class="sub">{secs:.1f}s</td></tr>')
    bad = [c for c in checks if c[1] == "fail"]
    h += "</table>" + (f'<div class="banner red">{len(bad)} source(s) not working — picks that need them will be '
                       'missing or less accurate. Send me the message if it keeps happening.</div>' if bad else
                       '<div class="banner blue">Everything it needs is reachable.</div>')
    return h + "</div></div>"


# ---------------------------------------------------------------- the app

# ================================================================ HELP / FAQ =====
# Plain-English guide shown in the app's ❓ Help tab. Edit freely — it's just text.

FAQ = [
    ("🎾 Tennis", [
        ("How do I use the tennis tab?",
         "**🎾 Tennis → Find tennis picks.** Every ATP/WTA singles match of the day shows up with each player's "
         "win chance, the **fair odds** (what the bet is really worth), and the best price at ~10 sportsbooks and "
         "Kalshi. ✅ marks a bet that pays more than it should: at least a 3% average return at the best price, "
         "and at least a 30% chance to win. Tick the ones you play → **Save ticked bets**. They're graded "
         "automatically with your other picks. If a match has no odds posted, bet the side only if your book "
         "pays more than the fair odds shown."),
        ("What goes into a tennis pick?",
         "A rating for every player overall and on each surface (built from 9 seasons of tour-level results, "
         "bigger wins count more), ranking points, best of 3 vs 5, small events vs big ones, the warm-up week "
         "before a Slam, games played the last 3 days and the last 2 weeks (fatigue, qualifying included), weeks "
         "off (rust), retiring/withdrawing recently (injury), changing continents (jet lag), form vs "
         "expectation, indoor record, head-to-head beyond what ratings expect, home crowd, serve and return "
         "strength (points won on serve and on return), height, age past 30, lefty vs righty and minutes on court. "
         "Altitude, indoor/outdoor, surface and each player's tiebreak habit (big servers) set the total games. "
         "The weights are re-learned from the last 3 seasons every time it rebuilds."),
        ("Why does the final chance mostly follow the market?",
         "Because on past seasons the closing betting price predicted winners better than the model did, and "
         "a mix that ignored that would cost you money. Pythia learns how much to trust each side from real "
         "closing odds (see **How it's doing**). Its edge in tennis comes mainly from (1) favorites winning a bit "
         "more often than their odds say, and (2) price gaps: one book or Kalshi paying more than the sharp "
         "consensus. When there's no price at all, the model's own number is used."),
        ("Does it do Underdog tennis props?",
         "Yes — **games won, aces and double faults**. Pythia reads Underdog's tennis lines when Underdog's board "
         "can be read from here, or type a line in **One match**. Aces/double faults come from each player's own "
         "rate on that surface, what the opponent usually allows, height and how many points he'll serve; on "
         "2025-26 matches it never saw, the ace projection missed by 2.6 a match (men) / 1.6 (women) vs 3.4 / 2.0 "
         "for a plain surface average, and its over/under chances matched how often they actually hit. Serve "
         "stats come from the free match files, which stop in April 2026 — newer matches update the ratings "
         "(from Kalshi and ESPN) but not the serve numbers."),
        ("Which tournaments does it cover?",
         "ATP and WTA tour events (ESPN's schedule), plus ATP Challengers, WTA 125s and ITF events that Kalshi "
         "lists. Lower levels have thinner records, so those picks are less certain — the card says so."),
        ("Why are there no matches right now?",
         "The main tour is off from late November to the end of December, but Challengers, WTA 125s and ITF "
         "events keep going — Pythia lists those from Kalshi. If even those are empty, Kalshi's feed couldn't be "
         "read (check **How it's doing + data check**). **One match** works any day."),
    ]),
    ("🚀 Getting started — a normal day", [
        ("What should I do each day?",
         "1. **⭐ Best bets** → pick your sports → **Find best bets**. Wait for the bar to finish "
         "(the first run of the day is the slow one).\n"
         "2. Read the picks. Each one shows its **chance**, its **reasons**, and a ⭐ if it clears the bar.\n"
         "3. Tick **only the bets you actually play** → **Save the ticked bets as MY picks**.\n"
         "4. Right before games start: **📒 My picks → ⏱️ Pre-game check** (catches late injury news).\n"
         "5. Next day: results fill in by themselves (the app grades finished games every couple of hours "
         "while it's open), or press **📒 My picks → Grade finished picks** to do it right away."),
        ("Why is the first run slow?",
         "The first time the app looks at a team each day it downloads that team's games from ESPN. After "
         "that they're saved (in your Google Drive in Colab), so later runs are much faster. When the app "
         "opens it also starts downloading today's NBA/NFL teams in the background — if you wait a few "
         "minutes before your first scan, it starts warm."),
        ("Which tab do I use for what?",
         "**⭐ Best bets** — let the app find the best props and game picks for the day.\n\n"
         "**🔎 Player prop** — check ONE prop you're curious about (a player, a stat, a line).\n\n"
         "**🧩 Build an entry** — paste the picks you're thinking of; it ranks them and finds the best "
         "2–6 pick Underdog entry.\n\n"
         "**🏟️ Game picks** — spreads, totals and moneylines for every game, or one game in detail.\n\n"
         "**📒 My picks** — your record, profit, what's working, and the pre-game check.\n\n"
         "**🧪 Backtest** — how the model would have done this season against real lines.\n\n"
         "**⚙️ Settings** — data check, keys, bankroll, payouts, colors, updates."),
    ]),
    ("🎟️ Building your slips (2- to 6-pick)", [
        ("How do I get my 2-, 3-, 4-, 5- and 6-pick slips?",
         "1. **⭐ Best bets** → **Find best bets**.\n"
         "2. Tick the bets you like (props and game picks both work — spreads, to-win, totals).\n"
         "3. Press **🎟️ Build 2–6 pick slips from ticked bets**. You get one slip of each size.\n"
         "4. Set your stake per slip and press **💾 Save all slips** so My picks tracks them.\n"
         "5. About an hour before games: **📒 My picks → ⏱️ Pre-game check**. It re-checks every pick in "
         "your slips, takes out anyone ruled out (or picks the model flipped on), and builds the slips again. "
         "Anything swapped in is marked **NEW**. Save again if you haven't placed them yet — it replaces the "
         "earlier ones."),
        ("What rules does it follow?",
         "**Games spread out** — a game shows up in at most 2 slips (change it with the slider). On Dec 3, "
         "seven legs from Cavs–Bulls sat in three slips and all three lost together; this stops that.\n\n"
         "**One leg per game inside a slip** — unless two legs help each other (a **stack**, like a team's "
         "spread + to win: if they cover, they won).\n\n"
         "**Strongest picks go in the smallest slips**, and each slip takes the combo with the best chance "
         "of ALL its legs hitting.\n\n"
         "**Repeats are allowed but avoided** — it only reuses a pick when every fresh option is clearly "
         "worse, and it warns you in orange when it does."),
        ("How many bets should I tick?",
         "All five slips use 20 leg spots. To fill them **without repeats and with games spread out**, tick "
         "about **12 or more bets from at least 10 different games** (college hoops nights make this easy). "
         "Tick fewer and it still builds them, but with repeats or games in more slips — it tells you which. "
         "Tick fewer than 6 and the bigger slips get skipped."),
        ("What's “needs 4.2x+” on a slip?",
         "The payout the slip must beat to be worth it, given the chances of its legs. Underdog's Champions "
         "and boosted payouts aren't the standard ones, so compare this number to what Underdog actually "
         "shows for that slip."),
    ]),
    ("📖 Words you'll see", [
        ("Line / prop / over / under",
         "A **prop** is a bet on one player's stat. The **line** is the number to beat — e.g. *Ty Jerome "
         "points 21.5*. **Over** wins if he scores 22+; **under** wins at 21 or fewer. A .5 line can't tie."),
        ("Chance (the big %)",
         "The app's estimate of how often this pick wins — **64%** means it should hit about 64 times out "
         "of 100 picks like it. It's an estimate, not a promise; even 70% picks lose 3 times in 10."),
        ("Break-even",
         "The hit rate you need just to not lose money. Underdog's 2-pick power pays 3x, so each leg must hit "
         "**57.7%** of the time to break even (3-pick 6x: 55.0%; 6-pick 37.5x: 54.7%). The app only stars "
         "picks above the bar you choose in **How picky**."),
        ("“+3.2 pts over break-even”",
         "How far the chance is above break-even. Bigger = more edge. 1–3 points is a small edge, 5+ is big "
         "(and big edges deserve a second look for news the model might be missing)."),
        ("Projection",
         "The app's best guess for his actual number tonight, after every adjustment. If the projection is "
         "23.4 and the line is 21.5, the model leans over."),
        ("Power vs flex",
         "**Power**: every pick must hit, bigger payout. **Flex**: you can miss one (sometimes two) and still "
         "get paid something, smaller top payout. The entry builder tells you which pays better for your picks."),
        ("Spread / total / moneyline",
         "**Spread** — the favorite must win by more than the number (−4.5 = win by 5+); the underdog can lose "
         "by less and still win the bet. **Total** — combined points of both teams, over or under. "
         "**Moneyline (ML)** — just pick the winner; the odds say how much it pays."),
        ("American odds (−110, +150)",
         "**−110**: bet $110 to win $100 (a favorite or normal price). **+150**: bet $100 to win $150 (an "
         "underdog). The app turns these into chances for you."),
        ("Vig / no-vig / consensus",
         "Sportsbooks build a cut into their odds (the **vig**), so both sides add up to more than 100%. The "
         "app removes it (**no-vig**) to get the books' true opinion, then averages ~10 books (**consensus**)."),
        ("Market check",
         "On each prop, the app compares its own number with the sportsbooks' odds (and PrizePicks' line). "
         "Sportsbooks are hard to beat, so they get a big vote. If the model and the books disagree "
         "**sharply**, the pick becomes a PASS — that usually means news the model can't see."),
        ("Calibration / confidence",
         "Models are usually overconfident, so the app shrinks every chance toward 50%. As your picks get "
         "graded (and the season replay runs each day), it learns how much to shrink — the **confidence** "
         "number in My picks and Settings."),
        ("Backtest",
         "Replaying the past to see how the model WOULD have done. The 🧪 tab replays this season's game "
         "picks against the real closing lines. Props are graded against the real Underdog lines the app "
         "saw (that record grows every day you use it). It now also runs automatically once a day."),
        ("Closing line value (CLV)",
         "If the line moves toward your pick after you bet (e.g. you took over 21.5 and it closed at 23.5), "
         "you 'beat the close'. Doing that often is the best early sign of a real edge — better than "
         "win-loss over a small sample."),
        ("Push / void",
         "A **push** is a tie with the line (whole-number lines): that leg is removed, like Underdog does. "
         "**Void**: the player didn't play."),
        ("Kelly stake / bankroll / units / ROI",
         "**Bankroll** = the money you set aside for betting. The suggested **stake** is a quarter of the "
         "Kelly formula (a careful sizing rule) and never more than your max % per entry. **Units** = "
         "profit counted in bets of 1. **ROI** = profit ÷ amount staked."),
        ("How picky (Strict / Normal / Loose)",
         "**Strict** stars only 60%+ picks (fewer, stronger). **Normal** 57.7%+ (the 2-pick break-even). "
         "**Loose** 55%+ (more picks, smaller edges — fine for 5–6 pick entries)."),
        ("Same-game / linked legs",
         "Two picks from the same game move together (if the game is a blowout, starters sit). The entry "
         "builder accounts for that instead of pretending they're independent."),
    ]),
    ("🔎 Reading a prop card", [
        ("What's on the card?",
         "**Top**: the pick, the chance, and the verdict (LEAN / thin lean / PASS / SKIP).\n\n"
         "**Tiles**: season, last 5, last 10 averages, how many of his last 10 went over, rest days.\n\n"
         "**Chart**: his last 10 games vs the line (green = over).\n\n"
         "**Market check**: model vs sportsbooks vs final.\n\n"
         "**How the number was built**: every adjustment (defense, pace, injuries, role, blowout risk, "
         "weather…) with its multiplier — ×1.05 means +5%.\n\n"
         "**Reasons**: ▲ for the pick, ▼ against. **Nearby lines**: the chance at other lines."),
        ("What do LEAN / PASS / SKIP mean?",
         "**LEAN** — clears break-even with room to spare. **Thin lean** — barely clears it. **PASS** — not "
         "enough edge, or the model and sportsbooks disagree sharply. **SKIP** — he's out/doubtful or hasn't "
         "been playing; don't bet it."),
    ]),
    ("🧠 The edge tools", [
        ("Under/over lean",
         "People love betting overs, so pick'em lines often get shaded up a little. The app starts with a "
         "tiny half-point lean toward unders, then learns from graded props how far real results land from "
         "its OWN over chances (not from 50% — if the model already prices a high line right, no lean is "
         "needed). It never moves a chance more than 4 points."),
        ("🔗 Stacks",
         "Two legs from the same game that tend to win together — e.g. a QB's passing yards OVER and his top "
         "receiver's yards OVER. Underdog pays each leg as if they were unrelated, so a stack wins more often "
         "than the payout assumes. Entries now allow same-game legs when they help each other and still "
         "block ones that work against each other. Downside: they lose together too."),
        ("🆕 New lines, ↕ moved lines, ⚡ news since posted",
         "Every time the app loads Underdog's board it saves the lines, so it knows when each prop first "
         "appeared and whether it moved. **New** lines are the softest. A **moved** line shows which way "
         "money or news went. **⚡** means a teammate was ruled out today and Underdog hasn't moved the line "
         "yet — the kind of stale line sharp bettors hunt for. (It only knows about board loads you ran.)"),
        ("🛒 Line shopping",
         "If PrizePicks has a better line for the same pick (e.g. OVER 23.5 instead of 24.5), the app shows it "
         "with the chance at that line. Sleeper isn't included (no public board it can read)."),
        ("🎯 Middles",
         "When Underdog and PrizePicks disagree a lot, OVER the lower line + UNDER the higher one can both "
         "win if the result lands between them. The app shows how often that happens."),
        ("×0.85 payout → counts as …",
         "Underdog pays some legs more (×1.1) or less (×0.85). A discounted leg must hit more often to be "
         "worth it, so the app judges each leg by chance × payout, not chance alone."),
        ("Self-correction",
         "If the model keeps missing one stat in the same direction (say it over-projects rebounds by 0.6), "
         "the app learns that from graded props and corrects it — slowly, and capped at 8% of the line."),
        ("🧱 steady / 🎢 shaky minutes",
         "How consistent his minutes (or touches) have been over his last 10. Steady players are safer legs, "
         "especially in power plays where one miss loses everything."),
        ("Exposure and tilt warnings",
         "**Exposure**: too many entries riding on one player or one game — one bad night sinks them all. "
         "**Tilt**: bigger stakes or more entries right after a losing day — the classic chase. Both show up "
         "when you save and on My picks."),
    ]),
    ("🧪 Accuracy upgrade (Dec 6, 2026)", [
        ("What changed?",
         "Every change was tested on real games before it went in — about 14,000 NBA props from last season, "
         "6,000 college hoops player-games, 3,500 NFL props, and every NFL game since 1999 with a closing line. "
         "Graded at a line built from his recent average (real past lines aren't free), the error at the line "
         "dropped 2–3% in every NBA stat and 2–5% in NFL stats (most for rushing and receiving). Against real "
         "Underdog lines the gain will be smaller — the books know things too — and it's lower error, not "
         "that many more wins.\n\n"
         "**1. A better projection.** His expected minutes (football: touches) × what he produces per minute, "
         "both leaning on recent games, and a 6-minute garbage-time game barely counts toward his per-minute "
         "rate. QBs and receivers use a plain recent-games average instead (that tested better).\n\n"
         "**2. Honest ranges.** How much a player's number swings is now measured from his own real misses, "
         "mixed with the league-wide swing for players at his level until he has 40 games. The old ranges "
         "were too narrow, which made long shots look safer than they are.\n\n"
         "**3. Lopsided stats get a lopsided curve.** Rushing and receiving yards have lots of short days and a "
         "few huge ones, so the bell curve overrated overs. They now use a skewed curve.\n\n"
         "**4. Teammates in AND out** (see below).\n\n"
         "**5. NFL game picks:** key numbers (3 and 7), honest win chances for favorites, and the starting "
         "QB are now part of the math."),
        ("Teammates in / out — what is it?",
         "His recent numbers already reflect who was playing next to him. What matters is what's DIFFERENT "
         "tonight:\n\n"
         "• A regular who'd been playing is **ruled out** → his minutes get shared. In real games, everyone "
         "left scored ~15% more when about 45 minutes of regulars sat.\n\n"
         "• A regular who'd been missing is **back** → his teammates' recent numbers were inflated "
         "(~6% fewer points, ~10% fewer rebounds when he returns).\n\n"
         "Each teammate counts by his minutes, how many of this player's recent games he was in, and his chance "
         "to play (out 0%, doubtful 10%, questionable 50%, probable 90%). A regular who sat only his last game "
         "or two and isn't on tonight's report counts as probably back (60%); longer absences only count once "
         "the report lists him as back. The total is capped at −20% / +30%. Pythia used to wait until a "
         "teammate had missed 3 games before adjusting, and never adjusted for players coming back."),
        ("Why did the back-to-back cut go away?",
         "In 2025-26 NBA games, players who suited up on the second night of a back-to-back scored and "
         "rebounded about as usual — the tired ones rest instead of playing badly. So the old −3% only pushed "
         "picks toward unders. The real back-to-back risk is a DNP, so check he's active. Same for 'now "
         "starting / moved to the bench': the new projection already follows his recent minutes, so that's "
         "shown as a reason but no longer moves the number."),
        ("NFL key numbers?",
         "NFL games end by exactly 3 points about 15% of the time and by 7 about 9% — far more than 2 or 9. "
         "The old math used a smooth bell curve. Now cover and win chances use the real shape of NFL margins, "
         "fit on every game since 1999, centered so the market's own number is still a coin flip. Half-points "
         "around 3 and 7 are priced properly. Example: a team the model has winning by exactly 3 covers −3.5 "
         "only 45.6% of the time (bell curve said 48.5%), and −2.5 at 54.4%. Whole-number spreads also show "
         "their push chance. Win chances got fixed too: the old curve underrated NFL favorites by 2–6 points "
         "(real 7-point favorites won 76%; it said 70%), which tilted moneyline picks toward underdogs."),
        ("NFL starting QB?",
         "When a team's main QB is ruled out, the model now takes points off that team: about 2.6 on average, "
         "more for a great starter or a weak backup (up to ~6). That's what closing spreads did in 927 backup "
         "starts since 2013. When a fill-in has already been starting, the team's rating still holds some of "
         "the usual QB's games, so points come off by that share (e.g. a backup starting his 2nd game for a "
         "star whose games are still 80% of the rating). It also works the other way: a better starter coming "
         "back (listed probable or questionable) adds points. QBs are judged on their EPA per play (nflverse). "
         "College football doesn't have this yet — you still get the warning there."),
        ("Why does it skip some players who show 0s but weren't a DNP?",
         "In football, a backup who only covers kicks (or plays a few blocking snaps) is in the stats for that "
         "game with 0 touches, so Underdog logs a 0, not a DNP. About 1 in 7 NFL skill-player games this season "
         "are like that. When a book still posts a line on him, his role is usually changing (the player ahead "
         "of him is hurt, or he's been promoted) — but the model only sees the zeros and would call a confident "
         "UNDER. So it now skips him: under 2 touches a game over his last 4, or 0 in that stat in all of his last "
         "4 with under 5 touches a game (TD props excepted, since 0 TDs is normal for starters). Basketball: under "
         "8 minutes a game over his last 4. The pick shows 'No recent role' and why."),
        ("Round 2 (later Dec 6) — what else changed?",
         "Same rule: tested on real games first, kept only what won.\n\n"
         "**Slips: linked legs measured, not guessed.** How two legs in one game move together now comes from "
         "real games (NBA 2025-26, college hoops, NFL 2023-26). Teammates' points barely move together in the "
         "NBA (+0.02; it used to assume −0.08), a point guard's assists feed his teammates' points (+0.11), "
         "opposing NFL running backs work against each other (−0.15), and a QB's TDs ride with the game total "
         "(+0.47). Props now link to spreads too: a running back's yards go with his team covering (+0.27). "
         "Two particular players' own history did not predict their link any better than these averages "
         "(tested), so that guesswork is gone.\n\n"
         "**NFL teammates in/out.** Targets and carries a regular frees up when he's ruled out, or takes back "
         "when he returns. WR1 out → the other receivers ~+13% catches and the QB ~−7% passing yards; RB1 out → "
         "the backup ~+45% carries. NFL 'questionable' counts as 75% to play.\n\n"
         "**Matchup = the whole defense.** What the opponent allows in that stat as a team predicted 2–4× "
         "better than 'allows X to guards', so that's what's used now (half strength for scoring stats when "
         "Vegas' team total is already in).\n\n"
         "**NFL usage trend by position.** A QB whose snaps dropped keeps dropping (stronger now); for backs "
         "and receivers the new projection already had most of it (weaker now).\n\n"
         "**NBA / college game picks: injuries.** An out regular costs 18% of his points per game × how much "
         "he's been in their recent games (explained ~50% more of the misses than the old rule).\n\n"
         "**NFL Vegas factor re-measured** (~90,000 player games, 2012-25). How much a player's number follows "
         "his team's implied total: yards barely (passing 0.08, receiving 0.10, catches 0.02 — all were 0.3), "
         "passing TDs a lot (0.5), rushing yards a little (0.15 — used to be ignored). Fit on 2012-22 and "
         "judged on 2023-25, it beat the old setting.\n\n"
         "**NFL weather for game totals.** Each mph of wind above 4 takes ~0.3 points off the total, and domes / "
         "calm days score ~1 point more than a weather-blind rating. Judged on 2020-25 games it beat the old "
         "steps (over/under side right 53.0% vs 52.6%). The closing total only moves about a third as much, "
         "so windy games have tended to go under it.\n\n"
         "**Prop weather (2026-12-06).** Bad weather used to cut passing but give the run game nothing, and "
         "the lower Vegas total even dragged rushing DOWN. On 2023-25 cold/windy NFL games, RBs beat their "
         "projections by ~9% and QBs threw ~15% under even the old cut. Now everything scales with how bad it "
         "is: wind (measured), cold (measured), and rain/snow by how much is forecast (a rule of thumb — no "
         "rain history to test). Running backs get +3% to +20% in bad weather, QBs and receivers get cut, and "
         "the Vegas total can't pull rushing down when weather is the reason it's low. Rain and snow are measured on "
         "the real kickoff conditions of 2012-25 games: snow ≈ +24% for RB rushing and −9% for receivers; rain "
         "≈ −6.5% for receivers and only a little for rushing.\n\n"
         "**The combined cap learns.** All game factors together start capped at ×0.70–×1.30 for football "
         "(×0.87–×1.13 basketball). Every day it checks graded props the cap cut short: if they kept landing "
         "past the capped number, that side widens; if even the capped number overshot, it narrows.\n\n"
         "**Tested and NOT added:** NFL team ratings from EPA per play (didn't beat the closing spread), an "
         "opponent's last-10-games defense (full season was better), players returning for team picks (no "
         "measurable effect), a bigger cold-weather effect (showed up in 2023-25 but not 2012-22), re-tuning "
         "the NFL matchup together with Vegas (worse on unseen games)."),
        ("Why might the confidence numbers move for a few weeks?",
         "The over/under lean and the per-stat self-corrections were learned from the OLD math, and some of "
         "them were patching problems this version fixes. They now start fresh and only learn from props "
         "graded with the new math, so nothing gets double-corrected. Confidence and the model-vs-sportsbook "
         "split still use the old graded props, but each counts about a third as much as a new one."),
    ]),
    ("🆕 Extra data sources", [
        ("Official injury reports",
         "NBA: the league's own injury report (posted every 15 minutes on game days) overrules ESPN's page "
         "when it's newer. NFL: the weekly game-status and practice reports (a missed practice that isn't a "
         "rest day counts as questionable). If either can't be read, ESPN's page is used as before."),
        ("With/without a teammate",
         "Basketball: replaced by **teammates in/out** (see Accuracy upgrade), which also works the day a "
         "teammate is first ruled out, and when one comes back. His real with/without numbers still show as a "
         "reason when there are 3+ games of them. NFL uses the same idea with targets and carries (Round 2); "
         "college football still uses with/without."),
        ("Confidence by kind of stat",
         "Once a kind of stat has 40+ graded props (3-pointers, combos like P+R+A, points…), it gets its own "
         "confidence. Streaky ones get pulled toward 50% harder. Shown in My picks after grading."),
        ("NFL snap share, target share, air yards",
         "If a player's share of snaps, targets or deep targets over his last 3 games is well above or below his "
         "season, the projection moves (at most ±10%)."),
        ("College ratings (T-Rank and SP+)",
         "College basketball game picks blend in Bart Torvik's T-Rank (60%); college football blends SP+ "
         "(needs your free key). Live picks only — the season replay can't use them fairly."),
        ("Referees",
         "NBA crews are compared with the average crew on how far their games land from the closing total "
         "(from games already saved). Half of tonight's crew lean is added to the projected total, capped at "
         "3 points; points props move at most 2%."),
        ("🩺 Health check",
         "Every morning around 9 AM Central the app tests itself — data sources, a real prop and game, "
         "saving, the backup, background jobs. If something's wrong the header says so; copy the report from "
         "Settings → Health check and send it to Claude."),
    ]),
    ("🎟️ Slips & switched-off picks", [
        ("Why don't my slips all use my top picks?",
         "On purpose. A team's players appear in **at most 2 slips**, and a game in at most 2 — so one bad "
         "night for one team can't sink every slip. Slips also share picks as little as they can, so more of "
         "the bets you ticked get used. If it can't fill a slip without breaking that, it leaves the slip out "
         "and tells you — tick picks from more teams."),
        ("What does ⚡ (sharp book) mean?",
         "Pinnacle, Circa, BetOnline and the exchanges (Novig, ProphetX) are where professional bettors bet — "
         "their lines are the hardest to beat, so the app counts them 2–3x in every consensus and gives the "
         "markets a bit more say when one of them has the prop. On games it also shows when the sharp books "
         "and the public books disagree by a point or more. The app learns from graded props how much to trust "
         "the books vs its own model (Settings → Sportsbook odds)."),
        ("What's a ⚠️ line jump?",
         "When Underdog's line is way above a player's recent games (about 1.5× in football, 1.35× in "
         "basketball, and by a real amount), the book is usually pricing in news — a teammate out, a bigger "
         "role. If the model still says UNDER, it's probably missing that news, so the pick isn't starred "
         "and the card says why. Overs on those lines are unaffected."),
        ("How are my slips built?",
         "Smart slips (the default): 3-pick power slips, because 6x needs only 55% a leg and still cashes about "
         "1 time in 5. Every pick, player, team and game goes in ONE slip, so one miss costs one slip — on Dec 4 "
         "one missed leg sank four slips at once. A 2-pick only when both legs are 60%+ (3x needs 57.7%). Legs "
         "Underdog pays less for only go in if their chance × the cut still clears 55%. Stakes are a flat "
         "2.5% of your bankroll a slip (change it under Slip style). The $1 6-pick lottery is optional. The "
         "old one-of-each-size 2–6 ladder is still there under Slip style."),
        ("What does ⛔ switched off mean?",
         "Some kinds of pick keep losing (e.g. college 3-pointer unders). Once one kind has 40+ graded leans "
         "and is clearly under break-even, the app stops starring it and says why. It re-checks every morning "
         "and turns it back on by itself when the results recover. A whole stat goes off when the model's "
         "leans on it (any confidence) hit under 50% over 100+ graded checks — NBA rebounds, as of Dec 6. "
         "Game picks: moneylines stay out of Best bets unless you turn them on in Settings, and a sport's "
         "spreads or totals go off when the last 30 days of graded picks fall under 52.4%."),
    ]),
    ("📒 Tracking", [
        ("Does it learn from props I don't bet?",
         "Yes — that's most of its learning. Every prop it checks (in your scans AND in its own automatic "
         "scans around 10 AM and 4 PM Central) is logged with the real Underdog line and graded the next day. "
         "Those results tune its confidence, its over/under lean and its per-stat corrections. The automatic "
         "scans only happen while the app is awake (a Hugging Face Space naps after a long idle stretch)."),
        ("Which picks get tracked?",
         "**Your picks**: only the ones you tick and save. That's your record, profit and ROI.\n\n"
         "**The model's picks**: everything it recommends is saved separately and automatically, so you can "
         "see the model's own record next to yours.\n\n"
         "**Every prop it checks** is also logged against the real line — that's the props backtest."),
        ("How many picks before I trust the numbers?",
         "Honestly, a few hundred. Under ~100 graded picks, a record is mostly luck either way. Watch the hit "
         "rate vs break-even and whether you beat the closing line."),
    ]),
    ("💳 Sportsbook credits (The Odds API)", [
        ("What uses credits?",
         "Game lines: 3 credits per sport, saved for 6 hours. Props: 1 credit per stat per game, and Best "
         "bets only buys them for its strongest candidates, up to your per-run limit (Settings). Checking "
         "one prop in the Player prop tab costs 1. Seeing how many you have left is free."),
        ("What happens when I run out?",
         "Nothing breaks. Props are judged by the model (and PrizePicks' line, when available), and game "
         "picks use ESPN's single sportsbook — the same as before you had a key. The app keeps the last few "
         "credits in reserve for game lines and tells you when it's paused. Credits reset monthly."),
        ("How do I make them last?",
         "Run Best bets once a day, pick only the sports you'll bet, and lower 'Max credits per Best bets "
         "run' in Settings. The paid plan (about $30/month) covers checking everything."),
    ]),
    ("🛠️ Troubleshooting", [
        ("The progress bar seems stuck",
         "It's usually downloading — the bar shows how many games/files have come in. College basketball "
         "with 'Check every prop' is the slowest. Tomorrow's run is much faster."),
        ("“Couldn't load Underdog's board”",
         "Underdog sometimes blocks servers. Paste the lines you're looking at into the box instead "
         "(sport, player, stat, line — one per line)."),
        ("PrizePicks shows as blocked in the data check",
         "Normal — PrizePicks often blocks Colab. It's an optional extra."),
        ("How do I update the app?",
         "In Colab, just press ▶ on the cell again — it always downloads the newest version. Or Settings → "
         "Updates → Install update. Your picks and settings are never touched."),
        ("The phone link stopped working",
         "Colab links last while the Colab tab is running. Press ▶ again for a new link."),
    ]),
    ("⚠️ The honest part", [
        ("Will this make me money?",
         "Maybe — but most models, even good ones, end up near break-even against sportsbooks. The app's job "
         "is to find the softest lines and show its reasoning; the tracker's job is to tell you, honestly, "
         "whether it's working. Give it a few hundred picks before trusting it, and only bet what you're fine "
         "losing."),
        ("What can't it see?",
         "Late scratches announced after you run it, coaching decisions, motivation, and injury news that "
         "hasn't reached ESPN yet. Always run the pre-game check before games start."),
        ("Need help with gambling?",
         "If betting stops being fun, call or text **1-800-GAMBLER** (free, 24/7)."),
    ]),
]


def _guide(steps, tip=None):
    """The small 'how to use this tab' card at the top of each tab."""
    return ('<div class="se"><details class="guide-d"><summary>How this works</summary><div class="guide">' + "".join(
        f'<div class="step"><span class="num">{i}</span><span>{s_}</span></div>' for i, s_ in enumerate(steps, 1))
        + (f'<div class="tip">💡 {tip}</div>' if tip else "") + "</div></details></div>")


def hero_html():
    """Header with live status chips (credits, warm-up, daily backtest)."""
    chips = [f'<span class="hchip">v{_e(VERSION)}</span>']
    if odds_key():
        if _MKT.get("out"):
            chips.append('<span class="hchip warn">📈 Sportsbook credits used up — model only</span>')
        elif _MKT["credits_left"] is not None:
            chips.append(f'<span class="hchip">📈 {_MKT["credits_left"]} sportsbook credits left</span>')
        else:
            chips.append('<span class="hchip">📈 Sportsbook odds on</span>')
    else:
        chips.append('<span class="hchip dim">📈 Sportsbook odds off (Settings)</span>')
    if WARM["state"] == "running":
        chips.append(f'<span class="hchip">⏳ Warming up {WARM["teams_done"]}/{WARM["teams"]}</span>')
    elif WARM["state"] == "done":
        chips.append('<span class="hchip">✅ Today\'s teams loaded</span>')
    if HEALTH["state"] == "done" and HEALTH["problems"]:
        chips.append(f'<span class="hchip warn">🩺 {HEALTH["problems"]} problem(s) — Settings → Health check</span>')
    elif HEALTH["state"] == "done":
        chips.append('<span class="hchip">🩺 Health check OK</span>')
    if AUTO_SCAN["state"] == "running":
        chips.append('<span class="hchip">🔁 Auto-scan running</span>')
    elif AUTO_SCAN["last"]:
        chips.append(f'<span class="hchip">🔁 Auto-scan {_e(AUTO_SCAN["last"])}</span>')
    if AUTO_BT["state"] == "running":
        chips.append(f'<span class="hchip">🧪 Daily backtest: {_e(AUTO_BT["msg"])}</span>')
    elif AUTO_BT["state"] == "done":
        chips.append('<span class="hchip">🧪 Daily backtest done</span>')
    # compact app header: logo, name, the page you're on, and the status chips in one scrolling row
    pills = []
    for ch in chips:
        cls = "warn" if "hchip warn" in ch else "ok" if ("✅" in ch or "🩺 Health check OK" in ch) else ""
        txt = ch.split(">", 1)[1].rsplit("<", 1)[0]
        pills.append(f'<span class="pchip {cls}">{txt}</span>')
    return ('<div class="se"><div class="phead"><div class="top">'
            f'<span class="plogo" style="background-image:url(data:image/png;base64,{APP_ICON_PNG})"></span>'
            '<span class="pname">Pythia</span><span class="ppage"></span></div>'
            '<div class="pchips">' + "".join(pills) + "</div></div></div>")


def launch_app(share=True):
    import gradio as gr
    import inspect
    try:
        gr.close_all()        # re-running the Colab cell replaces the old app instead of stacking
    except Exception:  # noqa: BLE001
        pass
    try:
        learn_calibration()   # re-check now that Drive (and your log) may be connected
        _load_saved_payouts()
        load_saved_keys()
        _apply_auto_bt()
        start_warm_up()       # download today's teams in the background

        def _ten_warm():
            for t_ in TEN_TOURS:
                try:
                    ten_build(t_)
                except Exception as err:  # noqa: BLE001
                    log_error("tennis warm-up", err, level="warn")
        threading.Thread(target=_ten_warm, daemon=True).start()
    except Exception:  # noqa: BLE001
        pass
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    sports = list(SPORTS)
    accent = get_settings().get("theme") or "#7c3aed"
    css = _css(accent)
    theme = gr.themes.Soft()
    blocks_kw, launch_kw = {"title": "Pythia"}, {}
    if "css" in inspect.signature(gr.Blocks.__init__).parameters:
        blocks_kw.update(css=css, theme=theme)
    else:
        launch_kw.update(css=css, theme=theme)
    if "head" in inspect.signature(gr.Blocks.launch).parameters:
        launch_kw.update(head=APP_HEAD)
    elif "head" in inspect.signature(gr.Blocks.__init__).parameters:
        blocks_kw.update(head=APP_HEAD)

    def err_html(text):
        last = text.strip().splitlines()[-1] if text.strip() else "Something went wrong."
        if "Traceback" in text or "Error" in text:
            log_error("screen", text[-1500:])
        return f'<div class="se"><div class="banner red">{_e(last.lstrip("❌ "))}</div></div>'

    def run_prop(sport, player, stat, line, school, opponent, where, date, outs, backtest):
        if not _blank(player) or line is None:
            return '<div class="se"><div class="banner amber">Enter a player and a line.</div></div>', ""
        home = {"Home": True, "Away": False}.get(where)
        tm = [x.strip() for x in str(outs or "").split(",") if x.strip()] or None
        args = (analyze, sport, player.strip(), stat, float(line))
        kw = dict(opponent=_blank(opponent), home=home, team=_blank(school), game_date=_blank(date),
                  teammates_out=tm, show_backtest=bool(backtest), want_result=True)
        text, r = _capture(*args, **kw)
        if r and odds_key() and not (r.get("market") or {}).get("n_books") and not _MKT.get("out") \
                and (credits_left() is None or credits_left() > ODDS_RESERVE) \
                and r["stat"] in ODDS_MARKET.get(r["sport"], {}):
            try:   # one prop = 1 Odds API credit, then re-run with the sportsbook view (fast, cached)
                if fetch_book_props(r["sport"], r.get("team_name"), r["game_date"], [r["stat"]], budget=1) \
                        or market_view(r["sport"], r["player"], r["stat"], r["line"], r["spread"], r.get("team_name")):
                    text, r2 = _capture(*args, **kw)
                    r = r2 or r
            except Exception:  # noqa: BLE001
                pass
        _LAST["prop"] = r
        return (render_prop(r) if r else err_html(text)), text

    def run_slate(text, payout):
        picks, bad = parse_slate(text)
        if not picks:
            return '<div class="se"><div class="banner amber">Add at least one pick, one per line: NBA, Ty Jerome, PTS, 24.5</div></div>', ""
        if len(picks) > 14:
            return '<div class="se"><div class="banner amber">Keep it to 14 picks or fewer.</div></div>', ""
        _LAST["entries"], _LAST["entry_check"] = None, None
        out = _capture(slate, picks, payout=float(payout) if payout else None)
        note = ""
        if bad:
            note += '<div class="banner amber">Couldn\'t read: ' + _e(" | ".join(bad)) + "</div>"
        if len(picks) > MAX_LEGS:
            note += f'<div class="banner blue">Entries max out at {MAX_LEGS} legs — it picks the best combos from your {len(picks)}.</div>'
        warn = loss_limit_warning()
        if warn:
            note += f'<div class="banner red">{_e(warn)}</div>'
        html_ = render_slate()
        return (f'<div class="se">{note}</div>' + html_) if html_ else err_html(out), out

    def run_board(sport, date, deep, progress=gr.Progress()):
        _PROGRESS.update(fn=progress, lo=0.0, hi=0.9)
        progress(0, "Downloading scores…")
        text, df = _capture(team_picks, sport, _blank(date), deep=bool(deep), want_result=True)
        _PROGRESS.update(fn=None)
        if df is None or len(df) == 0:
            return err_html(text), text
        return render_table(df, f"{sport} game picks — ★ clears the bar"), text

    def run_game(sport, team, opp, date, backtest, progress=gr.Progress()):
        if not _blank(team):
            return '<div class="se"><div class="banner amber">Enter a team.</div></div>', ""
        _PROGRESS.update(fn=progress, lo=0.0, hi=0.9)
        progress(0, "Downloading scores…")
        text, ga = _capture(predict_game, sport, team.strip(), _blank(opp), _blank(date), bool(backtest),
                            want_result=True)
        _PROGRESS.update(fn=None)
        return (render_game(ga, sport.upper()) if ga else err_html(text)), text

    def run_best(sports_, date, use_board, props_text, max_props, deep, strict="Normal", every=False,
                 sort_by="Chance (highest first)", slot="All games", progress=gr.Progress()):
        if not sports_:
            return ('<div class="se"><div class="banner amber">Pick at least one sport.</div></div>', "",
                    gr.update(choices=[], value=[]), gr.update(choices=[], value=[]), gr.update())
        _LAST["entries"] = None
        progress(0, "Scanning games…")
        AUTO_SCAN["busy"] += 1
        try:
            text, b = _capture(best_bets, list(sports_), _blank(date), props_text or "", bool(use_board),
                               0 if every else int(max_props or 100), deep=bool(deep),
                               strictness=strict or "Normal", progress=lambda f, d: progress(f, d), want_result=True)
        finally:
            AUTO_SCAN["busy"] -= 1
        if b:
            _LAST["best_saved"] = pd.Timestamp.now(tz="America/Chicago")
            threading.Thread(target=save_last_best, daemon=True).start()
        return ((render_best(b, sort_by or "Chance (highest first)", slot=slot) if b else err_html(text)), text,
                gr.update(choices=list(best_choices(sort_by, slot=slot)), value=[]),
                gr.update(choices=best_teams(b), value=[]), gr.update(value=True))

    def current_choices():
        return _LAST.get("choices") or best_choices()

    def best_choices(sort_by=None, teams=None, hide_started=True, slot=None):
        """Every bet Best bets found (after the team / started / day-night filter), as tick-box
        labels — day games first, each marked ☀️ or 🌙 with its start time."""
        b = _LAST.get("best")
        out = {}
        if not b:
            return out
        b = filter_best(b, teams, hide_started, slot)
        _LAST["choices"] = out
        props = sort_props(list(b["props"]), sort_by or "Chance (highest first)") if b["props"] else []
        props = sorted(props, key=_slot_rank)

        def when(x):
            st_ = _item_start(x)
            ic, k = SLOT_ICON.get(_slot(st_), ""), _short_kick(st_)
            return f" · {ic} {k}" if k else ""
        n = 0
        for r in props:
            n += 1
            tm_ = f' ({r["my_team"]})' if r.get("my_team") else ""
            out[f'{n}. ⭐ {r["prob"]:.0%} · {r["player"]}{tm_} {r["pick"]} {r["line"]:g} {r["stat"]} '
                f'— {r["sport"]}{when(r)}'] = ("prop", r)
        for x in sorted(b["team"], key=_slot_rank):
            n += 1
            dog = " · underdog, priced as value" if x["bet"]["market"] == "ML" and x["bet"]["prob"] < 0.5 else ""
            out[f'{n}. ⭐ {x["bet"]["prob"]:.0%} · {x["ga"]["away"]} @ {x["ga"]["home"]} — {x["bet"]["label"]} '
                f'({x["sport"]}){dog}{when(x)}'] = ("team", x)
        for r in sorted(b.get("near_props", []), key=_slot_rank)[:40]:
            n += 1
            tm_ = f' ({r["my_team"]})' if r.get("my_team") else ""
            out[f'{n}. close call {r["prob"]:.0%} · {r["player"]}{tm_} {r["pick"]} {r["line"]:g} {r["stat"]} '
                f'— {r["sport"]}{when(r)}'] = ("prop", r)
        return out

    def save_best_mine(chosen):
        b = _LAST.get("best")
        if not b:
            return "Run Best bets first."
        if not chosen:
            return "Tick the bets you're actually playing first (or use Select all)."
        table_ = current_choices()
        msgs = []
        for label in chosen:
            kind, x = table_.get(label, (None, None))
            if kind == "prop":
                msgs.append(log_pick(x, source="me"))
            elif kind == "team":
                msgs.append(log_team_bet(x["sport"], x["ga"], x["bet"], source="me"))
        if not msgs:
            return "Those picks are from an older run — run Best bets again."
        extra = [f"⚠️ {w}" for w in exposure_warnings()]
        return "\n\n".join([f"Saved {len(msgs)} of the {len(table_)} bets found."] + extra + msgs)

    def save_game_bet():
        last = _LAST.get("game")
        if not last:
            return "Break down a game first."
        ok = [b for b in last["ga"]["bets"] if b["ok"]] or last["ga"]["bets"]
        if not ok:
            return "No lines posted for this game yet."
        return log_team_bet(last["sport"], last["ga"], max(ok, key=lambda x: x["prob"]), source="me")

    def ticked_legs(chosen):
        table_ = current_choices()
        legs = []
        for label in chosen or []:
            kind, x = table_.get(label, (None, None))
            if kind == "prop":
                legs.append(x)
            elif kind == "team":
                legs.append(team_leg(x["sport"], x["ga"], x["bet"]))
        return legs

    def run_ladder(legs, game_cap, empty_msg):
        if not legs:
            return (f'<div class="se"><div class="banner amber">{_e(empty_msg)}</div></div>', "",
                    gr.update(visible=False))
        save_settings(ladder_game_cap=int(game_cap or LADDER_GAME_CAP))
        try:
            res = build_ladder(legs, game_cap=int(game_cap or LADDER_GAME_CAP))
        except Exception as err:  # noqa: BLE001
            log_error("slip builder", err)
            return err_html(f"Couldn't build slips: {err}"), "", gr.update(visible=False)
        res["slot"] = ladder_slot(legs)
        _LAST["ladders"] = None          # the slips on screen are now these
        if res.get("slips"):
            save_ladder_store(res, keep_entries=True)
        return render_ladder(res), ladder_text(res), gr.update(visible=bool(res.get("slips")))

    def ladder_from_best(chosen, game_cap):
        if not _LAST.get("best"):
            return run_ladder([], game_cap, "Run Best bets first.")
        return run_ladder(ticked_legs(chosen), game_cap,
                          "Tick the bets you want in your slips first (at least 2 — 12+ from different games "
                          "fills all five slips without repeats).")

    def ladder_from_slate(game_cap):
        return run_ladder(_LAST.get("slate") or [], game_cap, "Press Rank picks first.")

    def save_ladder_btn(stake, replace, suggested):
        try:
            many = [r_ for r_ in (_LAST.get("ladders") or []) if r_ and r_.get("slips")]
            if many:       # after a pre-game check: day and night slips each replace only their own
                return "\n\n".join(save_ladder(r_, stake or 0, bool(replace), bool(suggested)) for r_ in many)
            return save_ladder(_LAST.get("ladder"), stake or 0, bool(replace), bool(suggested))
        except Exception as err:  # noqa: BLE001
            log_error("save slips", err)
            return f"⚠️ Couldn't save: {str(err)[:200]}"

    def save_entry(etype, stake, payout):
        msg = log_entry(_LAST.get("slate") or [], etype, stake or 0, payout or None)
        extra = [f"⚠️ {w}" for w in exposure_warnings()]
        tw = tilt_warning()
        return "\n\n".join([msg] + extra + ([tw] if tw else []))

    def save_key(key):
        if _blank(key):
            os.environ["CFBD_API_KEY"] = key.strip()
            save_settings(cfbd_key=key.strip())
            return "✅ College football key saved — it'll be remembered next time."
        return "Paste your key from collegefootballdata.com/key"

    def save_odds(key, per_run):
        kw = {"odds_credits_per_run": int(per_run or ODDS_CREDITS_PER_RUN)}
        if _blank(key):
            kw["odds_api_key"] = key.strip()
        save_settings(**kw)
        if not odds_key():
            return "Paste your free key from the-odds-api.com first."
        try:
            n = len(odds_events("NBA"))
            return f"✅ Key works ({n} NBA games listed). Up to {kw['odds_credits_per_run']} credits per Best bets run. " + market_status()
        except Exception as err:  # noqa: BLE001
            return f"Saved, but the test failed: {err}"

    def stats_for(sport):
        return gr.update(choices=STATS[sport], value=STATS[sport][0])

    def players_for(sport):
        if sport != "NBA":
            return gr.update(choices=[], value=None)
        try:
            return gr.update(choices=nba_player_list())
        except Exception:  # noqa: BLE001
            return gr.update(choices=[])

    def tracker_view():
        df = load_picks()
        df = df[df["source"] != "model"]    # your bets; the model's daily picks are summarized above
        view = df[["id", "game_date", "source", "sport", "player", "stat", "line", "pick", "prob",
                   "actual", "result", "entry_id"]].copy()
        view["prob"] = (pd.to_numeric(view["prob"], errors="coerce") * 100).round().astype("Int64").astype(str) + "%"
        return render_tracker(), view.iloc[::-1], tracker_report()

    def do_grade():
        msg = grade_picks(verbose=False)
        html_, view, rep_ = tracker_view()
        return (f'<div class="se"><div class="banner blue" style="white-space:pre-line;font-weight:400">{_e(msg)}</div></div>'
                + html_), view, rep_

    def restore(f):
        if f is None:
            return "No file."
        path = f if isinstance(f, str) else getattr(f, "name", None)
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        missing = [c for c in ("player", "stat", "line", "pick") if c not in df.columns]
        if missing:
            return f"That file is missing columns: {missing}"
        for c in TRACK_COLS:
            if c not in df.columns:
                df[c] = ""
        save_picks(df[TRACK_COLS])
        learn_calibration(force=True)
        return f"✅ Restored {len(df)} picks."

    def save_money(bank, maxpct, limit, same):
        st = save_settings(bankroll=float(bank or 0), max_stake_pct=float(maxpct or 3),
                           daily_loss_limit=float(limit or 0), allow_same_game=bool(same))
        return (f"✅ Saved. Bankroll ${st['bankroll']:,.2f} · max {st['max_stake_pct']:g}% per entry"
                + (f" · daily limit ${st['daily_loss_limit']:,.0f}" if st["daily_loss_limit"] else "")
                + (" · same-game combos allowed" if st["allow_same_game"] else ""))

    def run_pregame(progress=gr.Progress()):
        progress(0, "Re-checking your saved picks…")
        text, rows = _capture(pregame_check, want_result=True)
        html_ = render_pregame(rows) if isinstance(rows, list) else err_html(text)
        today_ = str(_day().date())
        todo = []
        for sl in ("day", "night", "all"):
            saved = _load_store(LADDER_FILES[sl], {})
            if saved.get("date") != today_ or not saved.get("legs"):
                continue
            if all(_started(l.get("game_start")) for l in saved["legs"]):
                continue               # those games are underway — nothing left to change
            todo.append(sl)
        if not todo:
            _LAST["ladders"] = None
            return html_, "", gr.update(visible=False)
        names = {"day": "☀️ Day slips", "night": "🌙 Night slips", "all": "Your slips"}
        out_h, out_t, done = html_, [], []
        for i, sl in enumerate(todo):
            progress(0.5 + 0.5 * i / len(todo), f"Re-checking your {names[sl].split(' ', 1)[-1].lower()}…")
            try:
                res, changes = rebuild_ladder(slot=sl)
            except Exception as err:  # noqa: BLE001
                log_error("rebuild slips", err)
                out_h += err_html(f"Couldn't rebuild your {names[sl].lower()}: {err}")
                continue
            if res is None:
                continue
            if len(todo) > 1:
                out_h += f'<div class="se"><div class="section">{names[sl]}</div></div>'
                out_t.append(f"===== {names[sl].split(' ', 1)[-1].upper()} =====")
            out_h += render_ladder(res, changes)
            out_t.append(ladder_text(res))
            done.append(res)
        _LAST["ladders"] = done
        return out_h, "\n\n".join(out_t), gr.update(visible=any(r_.get("slips") for r_ in done))

    def run_backtest(sport_, last, strict, progress=gr.Progress()):
        progress(0, "Starting…")
        text, sm = _capture(backtest_real, sport_, bool(last), strict or "Normal",
                            lambda f, d: progress(f, d), want_result=True)
        threading.Thread(target=save_cache, daemon=True).start()
        if not sm:
            return err_html(text), text
        try:
            learned = learn_from_backtest(sport_, sm)
        except Exception as err:  # noqa: BLE001
            learned = f"(couldn't apply the results: {err})"
        return (f'<div class="se"><div class="banner blue">🧠 What the model does with this: {_e(learned)}</div></div>'
                + render_backtest(sm)), text

    def save_theme(color):
        save_settings(theme=color)
        return f"✅ Theme color saved ({color}). It'll be used every time you open the app."

    def _safe(fn):
        """Any Settings button: show a plain message instead of a red error box."""
        import functools

        @functools.wraps(fn)
        def run(*a):
            try:
                return fn(*a)
            except Exception as err:  # noqa: BLE001
                log_error(f"Settings: {fn.__name__}", err)
                msg = str(err)
                if msg.startswith("✋"):
                    return msg[1:].strip()
                if "401" in msg or "Unauthorized" in msg or "Invalid user token" in msg:
                    msg = "Hugging Face rejected the token — the HF_TOKEN secret must be a WRITE token (starts with hf_)."
                elif "403" in msg or "Forbidden" in msg:
                    msg = ("Hugging Face says the token can't write there — make it a WRITE token, and make sure "
                           "PYTHIA_DATASET starts with YOUR username.")
                return f"⚠️ Didn't work: {msg[:300]}"
        return run

    st0 = get_settings()
    set_accent_js = "(c) => { document.documentElement.style.setProperty('--se-accent', c); return c; }"

    def ladder_save_box():
        """Stake + save controls for a set of built slips (hidden until there are slips)."""
        with gr.Column(visible=False) as box:
            with gr.Accordion("📋 Slips as plain text (to read off while building them on Underdog)", open=False):
                txt = gr.Code(language=None, lines=14)
            with gr.Row():
                stake_ = gr.Number(label="Stake per slip $", value=float(st0.get("ladder_stake") or 10))
                sugg_ = gr.Checkbox(value=(st0.get("slip_plan") or "smart") == "smart",
                                    label="Use suggested stakes instead",
                                    info="Smart slips: the % of bankroll set under Slip style ($1 for the lottery). "
                                         "Ladder: quarter-Kelly")
                repl_ = gr.Checkbox(value=True, label="Replace the slips I saved earlier today",
                                    info="Turn off if you already placed the earlier ones on Underdog")
            save_ = gr.Button("💾 Save all slips as my Underdog entries", variant="primary")
            msg_ = gr.Markdown()
        save_.click(save_ladder_btn, [stake_, repl_, sugg_], msg_)
        return box, txt

    SLIP_PLANS = {"Smart: 3-pick slips, no repeats (recommended)": "smart",
                  "Ladder: one slip of each size 2–6": "ladder"}

    def slip_style_controls():
        """How slips get built — saved to settings, so the pre-game rebuild uses the same plan."""
        cur = st0.get("slip_plan") or "smart"
        with gr.Accordion("Slip style", open=False):
            plan_ = gr.Radio(list(SLIP_PLANS), value=next(k for k, v in SLIP_PLANS.items() if v == cur),
                             label="How to build slips",
                             info="Smart: 3-pick power slips (6x needs 55% a leg), each pick/game/team in one slip, "
                                  "a 2-pick only when both legs are 60%+, legs that pay less left out")
            with gr.Row():
                mx_ = gr.Number(label="Most slips a day", value=int(st0.get("max_slips") or SMART_MAX_SLIPS),
                                precision=0, minimum=1, maximum=8)
                pct_ = gr.Number(label="Stake per slip, % of bankroll",
                                 value=float(st0.get("slip_stake_pct") or SLIP_STAKE_PCT), minimum=0.5, maximum=10)
                lot_ = gr.Checkbox(value=bool(st0.get("lottery", False)),
                                   label=f"Add a ${LOTTERY_STAKE:g} 6-pick lottery slip")
            m_ = gr.Markdown()
        plan_.change(_safe(lambda v: (save_settings(slip_plan=SLIP_PLANS.get(v, "smart")), "✅ Saved.")[1]), plan_, m_)
        mx_.change(_safe(lambda v: (save_settings(max_slips=int(v or SMART_MAX_SLIPS)), "✅ Saved.")[1]), mx_, m_)
        pct_.change(_safe(lambda v: (save_settings(slip_stake_pct=float(v or SLIP_STAKE_PCT)), "✅ Saved.")[1]), pct_, m_)
        lot_.change(_safe(lambda v: (save_settings(lottery=bool(v)), "✅ Saved.")[1]), lot_, m_)

    def game_cap_slider():
        return gr.Slider(1, 4, value=int(st0.get("ladder_game_cap") or LADDER_GAME_CAP), step=1,
                         label="Most slips one game can be in (Ladder style only)",
                         info="Smart slips always keep each game in one slip")

    with gr.Blocks(**blocks_kw) as demo:
        hero = gr.HTML(hero_html(), elem_id="phead")
        update_banner = gr.HTML()
        with gr.Tabs(elem_id="ptabs") as main_tabs:
            with gr.Tab("⚡ Quick slips", id="slips"):
                gr.HTML(_guide(["Pick <b>Today</b> or <b>Tomorrow</b>, then press <b>☀️ Day slips</b> or <b>🌙 Night slips</b>.",
                                "It takes the highest-rated picks itself and builds Smart slips — nothing to tick.",
                                "Place them on Underdog, then press <b>Save</b> so they're tracked."],
                               "Reuses a scan from the last 75 minutes (yours or the automatic 10 AM / 4 PM one), "
                               "so it's instant then — otherwise it scans first (a minute or two)."))
                with gr.Row():
                    qwhen = gr.Radio(["Today", "Tomorrow"], value="Today", label="Which day")
                    qdate = gr.Textbox(label="Or type a date", placeholder="2026-12-08",
                                       info="Leave blank to use Today / Tomorrow")
                with gr.Row():
                    qday = gr.Button("☀️ Day slips", variant="primary")
                    qnight = gr.Button("🌙 Night slips", variant="primary")
                    qall = gr.Button("All games that day")
                with gr.Row():
                    qsports = gr.CheckboxGroup(sports, value=st0.get("auto_scan_sports") or ["NBA", "NFL"],
                                               label="Sports")
                    qfresh = gr.Checkbox(value=False, label="Run a fresh scan (ignore the recent one)")
                with gr.Row():
                    qmax = gr.Slider(10, 400, value=int(st0.get("quick_max") or QUICK_MAX_DEFAULT), step=10,
                                     label="Max props to check",
                                     info="Underdog posts hundreds — more = slower, but nothing missed")
                    qevery = gr.Checkbox(value=bool(st0.get("quick_every", False)),
                                         label="Check every prop (ignores the max)")
                qmax.release(_safe(lambda v: save_settings(quick_max=int(v))), qmax, None)
                qevery.change(_safe(lambda v: save_settings(quick_every=bool(v))), qevery, None)
                slip_style_controls()
                qout = gr.HTML()
                qbox, qtxt = ladder_save_box()

                def run_quick(slot, sports_, fresh, qw="Today", qd="", qm=QUICK_MAX_DEFAULT, qe=False,
                              progress=gr.Progress()):
                    if not sports_:
                        return ('<div class="se"><div class="banner amber">Pick at least one sport.</div></div>', "",
                                gr.update(visible=False))
                    try:
                        day_ = quick_day(qw, qd)
                    except ValueError as err:
                        return (f'<div class="se"><div class="banner amber">{_e(str(err))}</div></div>', "",
                                gr.update(visible=False))
                    try:
                        progress(0, f"Getting {_day_word(day_)}'s picks…")
                        res, why = quick_slips(slot, list(sports_), bool(fresh),
                                               progress=lambda f, d: progress(f, d), date=day_,
                                               max_props=0 if qe else int(qm or QUICK_MAX_DEFAULT))
                    except Exception as err:  # noqa: BLE001
                        log_error("quick slips", err)
                        return err_html(f"Couldn't build quick slips: {err}"), "", gr.update(visible=False)
                    if res is None:
                        return (f'<div class="se"><div class="banner amber">{_e(why)}</div></div>', "",
                                gr.update(visible=False))
                    return render_ladder(res), ladder_text(res), gr.update(visible=bool(res.get("slips")))
                for btn_, sl_ in ((qday, "day"), (qnight, "night"), (qall, None)):
                    btn_.click(lambda sp, fr, qw, qd, qm, qe, progress=gr.Progress(), _sl=sl_:
                               run_quick(_sl, sp, fr, qw, qd, qm, qe, progress),
                               [qsports, qfresh, qwhen, qdate, qmax, qevery], [qout, qtxt, qbox])
            with gr.Tab("⭐ Best bets", id="best"):
                gr.HTML(_guide(["Pick your sports (and a date if it isn't today).",
                                "Press <b>Find best bets</b> — the first run of the day is the slow one.",
                                "Tick the bets you're actually playing and press <b>Save</b>."],
                               "New here? The ❓ Help tab explains every word on this screen."))
                # A plain Column, not gr.Group: Safari (Mac and iPhone) collapses gr.Group's nested
                # flex box to zero height, which hid Sports, Date, How picky and the props slider.
                with gr.Column():
                    with gr.Row():
                        bsports = gr.CheckboxGroup(sports, value=["NBA"], label="Sports",
                                                   info="Each extra sport adds time on its first run of the day")
                        bdate = gr.Textbox(label="Date (blank = today)", placeholder="2026-12-01")
                        bstrict = gr.Dropdown(list(STRICTNESS), value="Normal", label="How picky",
                                              info="Strict 60%+ · Normal 57.7% (2-pick break-even) · Loose 55%")
                    with gr.Row():
                        bmax = gr.Slider(10, 400, value=int(st0.get("best_max") or 100), step=10,
                                         label="Max props to check",
                                         info="Underdog posts hundreds — more = slower, but nothing missed")
                        ball = gr.Checkbox(value=bool(st0.get("best_every", False)),
                                           label="Check every prop (ignores the max)")
                    bmax.release(_safe(lambda v: save_settings(best_max=int(v))), bmax, None)
                    ball.change(_safe(lambda v: save_settings(best_every=bool(v))), ball, None)
                with gr.Accordion("More options", open=False):
                    with gr.Row():
                        bboard = gr.Checkbox(value=True, label="Load Underdog's board automatically")
                        bdeep = gr.Checkbox(value=True, label="Injury impact on game picks")
                    bprops = gr.Textbox(lines=3, label="Or paste lines yourself (sport, player, stat, line — one per line)",
                                        placeholder="NBA, Ty Jerome, PTS, 21.5\nNFL, Josh Allen, PASS_YDS, 245.5",
                                        info="Use this if Underdog's board won't load, or to check specific lines")
                gob = gr.Button("🔍 Find best bets", variant="primary", size="lg")
                with gr.Row(visible=False) as bfilt:
                    bsort = gr.Dropdown(list(PROP_SORTS), value="Chance (highest first)", label="Sort props by")
                    bteams = gr.Dropdown(choices=[], value=[], multiselect=True, label="Only these teams",
                                         info="Leave empty for every team")
                    bhide = gr.Checkbox(value=True, label="Hide games that already started")
                    bslot = gr.Radio(list(SLOTS), value="All games", label="Games",
                                     info="Split at 4 PM Central — build day slips and night slips separately")
                outb = gr.HTML()
                with gr.Column(visible=False) as bres:
                    gr.HTML('<div class="se"><div class="section">✅ Which ones are you playing?</div><div class="sub">'
                            'Tick only those, then save — My picks tracks your real bets, not everything the scan found. '
                            "(The model's own record is kept separately and automatically.)</div></div>")
                    bpick = gr.CheckboxGroup(choices=[], value=[], label="Bets found (⭐ = clears the bar)")
                    with gr.Row():
                        gr.Button("Select all ⭐").click(
                            lambda: gr.update(value=[k for k in current_choices() if "⭐" in k]), None, bpick)
                        gr.Button("Clear").click(lambda: gr.update(value=[]), None, bpick)
                        saveb = gr.Button("💾 Save the ticked bets as MY picks", variant="primary")
                    saveb_msg = gr.Markdown()
                    gr.HTML('<div class="se"><div class="section">🎟️ Build my slips</div><div class="sub">'
                            "Smart (default): 3-pick power slips from the bets you ticked, strongest first, with every "
                            "pick, player, team and game in one slip only — so one miss costs one slip. A 2-pick slip only "
                            "when two 60%+ picks are left. Switch to the old 2–6 ladder under Slip style. "
                            "Pick ☀️ Day or 🌙 Night above first to build that set on its own — saving one never "
                            "replaces the other. "
                            "The pre-game check (My picks) re-checks them and rebuilds if something changed.</div></div>")
                    slip_style_controls()
                    with gr.Row():
                        lcap = game_cap_slider()
                        lbtn = gr.Button("🎟️ Build slips from ticked bets", variant="primary")
                    lout = gr.HTML()
                    lbox, ltxt = ladder_save_box()
                with gr.Accordion("Full text", open=False):
                    outb_t = gr.Code(language=None, lines=20)
                gob.click(run_best, [bsports, bdate, bboard, bprops, bmax, bdeep, bstrict, ball, bsort, bslot],
                          [outb, outb_t, bpick, bteams, bhide]).then(
                    lambda: (gr.update(visible=bool(_LAST.get("best"))), gr.update(visible=bool(_LAST.get("best")))),
                    None, [bres, bfilt])

                def refilter(how, teams_, hide_, slot_):
                    if not _LAST.get("best"):
                        return "", gr.update()
                    return (render_best(_LAST["best"], how, teams_, bool(hide_), slot_),
                            gr.update(choices=list(best_choices(how, teams_, bool(hide_), slot_)), value=[]))
                for comp in (bsort, bteams, bhide, bslot):
                    comp.change(refilter, [bsort, bteams, bhide, bslot], [outb, bpick])
                saveb.click(save_best_mine, bpick, saveb_msg)
                lbtn.click(ladder_from_best, [bpick, lcap], [lout, ltxt, lbox])

            with gr.Tab("🔎 One prop", id="prop"):
                gr.HTML(_guide(["Choose the sport, start typing the player, pick the stat.",
                                "Type the line Underdog shows (e.g. 21.5) and press <b>Analyze</b>.",
                                "Read the verdict, the reasons and the market check. Save it if you play it."],
                               "College players: open More options and type the school."))
                with gr.Row():
                    sport = gr.Dropdown(sports, value="NBA", label="Sport")
                    player = gr.Dropdown(choices=[], value=None, label="Player (type to search)",
                                         allow_custom_value=True, filterable=True)
                    stat = gr.Dropdown(STATS["NBA"], value="PTS", label="Stat")
                    line = gr.Number(label="Line", value=None)
                with gr.Accordion("More options", open=False):
                    with gr.Row():
                        school = gr.Textbox(label="School — college only", placeholder="Duke")
                        opponent = gr.Textbox(label="Opponent (auto if blank)")
                        where = gr.Dropdown(["Auto", "Home", "Away"], value="Auto", label="Home/Away")
                        date = gr.Textbox(label="Game date (blank = today)", placeholder="2026-12-01")
                    with gr.Row():
                        outs = gr.Textbox(label="Teammates out (blank = injury report)", placeholder="Name, Name")
                        backtest = gr.Checkbox(value=True, label="Show backtest")
                go = gr.Button("🔎 Analyze", variant="primary", size="lg")
                out = gr.HTML()
                save1 = gr.Button("💾 Save this pick to My picks")
                save1_msg = gr.Markdown()
                with gr.Accordion("Full text", open=False):
                    out_t = gr.Code(language=None, lines=24)
                sport.change(stats_for, sport, stat).then(players_for, sport, player)
                go.click(run_prop, [sport, player, stat, line, school, opponent, where, date, outs, backtest], [out, out_t])
                save1.click(lambda: log_pick(_LAST["prop"]), None, save1_msg)

            with gr.Tab("🧩 Entry", id="entry"):
                gr.HTML(_guide(["Paste the picks you're considering — one per line: <b>sport, player, stat, line</b>.",
                                "Press <b>Rank picks + best entry</b>: it ranks them and finds the best 2–6 pick combo.",
                                "Save the entry with your stake so My picks can track profit."],
                               "College adds <code>team=School</code>; another day adds <code>date=2026-12-06</code>."))
                slate_box = gr.Textbox(lines=6, label="Picks", value=(
                    "NBA, Ty Jerome, PTS, 24.5\nNBA, Onyeka Okongwu, REB, 6.5\nNBA, Kevin Durant, PTS, 26.5"))
                entry_pay = gr.Number(label="Payout Underdog shows for your entry (optional)", value=None)
                go2 = gr.Button("Rank picks + best entry", variant="primary")
                out2 = gr.HTML()
                with gr.Row():
                    etype = gr.Dropdown(["power", "flex"], value="power", label="Entry type")
                    estake = gr.Number(label="Stake $", value=None)
                    epay = gr.Number(label="Payout x (blank = standard)", value=None)
                with gr.Row():
                    save2 = gr.Button("💾 Save picks")
                    save3 = gr.Button("🎟️ Save as Underdog entry", variant="primary")
                save2_msg = gr.Markdown()
                with gr.Accordion("🎟️ Build slips from these picks", open=False):
                    slip_style_controls()
                    with gr.Row():
                        ecap = game_cap_slider()
                        ebtn = gr.Button("🎟️ Build slips (press Rank picks first)")
                    eout = gr.HTML()
                    ebox, etxt = ladder_save_box()
                with gr.Accordion("Full text", open=False):
                    out2_t = gr.Code(language=None, lines=20)
                go2.click(run_slate, [slate_box, entry_pay], [out2, out2_t])
                save2.click(lambda: "\n\n".join(log_pick(l) for l in _LAST["slate"]) or "Rank some picks first.",
                            None, save2_msg)
                save3.click(save_entry, [etype, estake, epay], save2_msg)
                ebtn.click(ladder_from_slate, ecap, [eout, etxt, ebox])

            with gr.Tab("🏟️ Games", id="games"):
                gr.HTML(_guide(["Pick a sport and press <b>All games</b> to rank every game by edge.",
                                "Or type a team and press <b>Break down this game</b> for the full reasoning.",
                                "★ marks picks that clear the bar. Save the one you play."]))
                with gr.Row():
                    gsport = gr.Dropdown(sports, value="NBA", label="Sport")
                    gdate = gr.Textbox(label="Date (blank = today)", placeholder="2026-12-01")
                    gdeep = gr.Checkbox(value=False, label="Injury impact for every game (slower)")
                go3 = gr.Button("All games — best edges first", variant="primary")
                with gr.Row():
                    gteam = gr.Textbox(label="Team", placeholder="PHX or Alabama")
                    gopp = gr.Textbox(label="Opponent (optional)", placeholder="LAC")
                    gbt = gr.Checkbox(value=True, label="Show backtest")
                go4 = gr.Button("Break down this game")
                out3 = gr.HTML()
                save4 = gr.Button("💾 Save this game's best bet")
                save4_msg = gr.Markdown()
                with gr.Accordion("Full text", open=False):
                    out3_t = gr.Code(language=None, lines=24)
                go3.click(run_board, [gsport, gdate, gdeep], [out3, out3_t])
                go4.click(run_game, [gsport, gteam, gopp, gdate, gbt], [out3, out3_t])
                save4.click(save_game_bet, None, save4_msg)

            with gr.Tab("🎾 Tennis", id="tennis"):
                gr.HTML(_guide(["Press <b>Find tennis picks</b> — every ATP/WTA singles match of the day with its win "
                                "chance, fair odds and the best price at the books and Kalshi.",
                                "✅ = a bet that pays more than it should (3%+ average return at the best price). "
                                "Tick the ones you play and save them — they're graded automatically.",
                                "<b>One match</b> works any day, even in the off-season: type two players."],
                               tip="First run of the day downloads 9 seasons of results and rates every player "
                                   "(about a minute). After that it's quick."))
                with gr.Row():
                    ttours = gr.CheckboxGroup(list(TEN_TOURS), value=list(TEN_TOURS), label="Tours")
                    tdate = gr.Textbox(label="Date (blank = today)", placeholder="2027-01-05")
                    tonly = gr.Checkbox(value=False, label="Only show matches with a bet")
                tgo = gr.Button("🎾 Find tennis picks", variant="primary")
                tout = gr.HTML()
                tpick = gr.CheckboxGroup([], label="Bets to save (✅ first)")
                tsave = gr.Button("💾 Save ticked bets")
                tsave_msg = gr.Markdown()
                with gr.Accordion("One match", open=False):
                    with gr.Row():
                        t1tour = gr.Dropdown(list(TEN_TOURS), value="ATP", label="Tour")
                        t1a = gr.Textbox(label="Player 1", placeholder="Jannik Sinner")
                        t1b = gr.Textbox(label="Player 2", placeholder="Carlos Alcaraz")
                    with gr.Row():
                        t1surf = gr.Dropdown(["Auto", "Hard", "Clay", "Grass"], value="Auto", label="Surface")
                        t1bo = gr.Dropdown(["Auto", "3", "5"], value="Auto", label="Best of")
                        t1in = gr.Dropdown(["Auto", "Outdoors", "Indoors"], value="Auto", label="Court")
                        t1city = gr.Textbox(label="City (optional — finds surface, altitude, home crowd)",
                                            placeholder="Melbourne")
                    with gr.Row():
                        t1ga = gr.Number(label="Player 1 games-won line (optional)", value=None)
                        t1gb = gr.Number(label="Player 2 games-won line (optional)", value=None)
                        t1tot = gr.Number(label="Total games line (optional)", value=None)
                with gr.Row():
                    t1aa = gr.Number(label="Player 1 aces line (optional)", value=None)
                    t1ab = gr.Number(label="Player 2 aces line (optional)", value=None)
                    t1go = gr.Button("Predict this match")
                with gr.Accordion("How it's doing + data check", open=False):
                    tstat_btn = gr.Button("Show backtest + data check")
                    tre_btn = gr.Button("Rebuild ratings now (new results)")
                    tstat = gr.HTML()

                def _ten_progress(progress):
                    return (lambda f, d="": progress(min(max(float(f), 0.0), 1.0), desc=d)) if progress else None

                def _ten_choices(cards):
                    ch = {}
                    for c in cards:
                        for bt in c["bets"]:
                            if bt["ok"]:
                                ch[("✅ " if bt["ok"] else "") + ten_bet_key(c, bt)] = (c, bt)
                    for c in cards:
                        for bt in c["bets"]:
                            k = ten_bet_key(c, bt)
                            if not bt["ok"] and (bt["market"] == "ML" or bt["ud"]):
                                ch[k] = (c, bt)
                    _LAST["tennis_choices"] = ch
                    return list(ch)

                def run_tennis(tours_, date, only, progress=gr.Progress()):
                    if not tours_:
                        return '<div class="se"><div class="banner amber">Pick ATP, WTA or both.</div></div>', gr.update()
                    try:
                        bd = ten_board(_blank(date), tours=tuple(tours_), progress=_ten_progress(progress))
                    except Exception as err:  # noqa: BLE001
                        log_error("tennis board", err)
                        return err_html(f"❌ {err}"), gr.update(choices=[], value=[])
                    _LAST["tennis"] = bd
                    return ten_render_board(bd, bool(only)), gr.update(choices=_ten_choices(bd["cards"]), value=[])

                def run_tennis_one(tour_, a_, b_, surf, bo_, court, city, ga_, gb_, tot_, date, aa_=None, ab_=None,
                               progress=gr.Progress()):
                    if not _blank(a_) or not _blank(b_):
                        return '<div class="se"><div class="banner amber">Type both players.</div></div>', gr.update()
                    try:
                        progress(0.05, desc="Loading ratings…")
                        ten_build(tour_, progress=_ten_progress(progress))
                        lines = {}
                        if _num(ga_) > 0:
                            lines.setdefault(a_.strip(), []).append(float(ga_))
                        if _num(gb_) > 0:
                            lines.setdefault(b_.strip(), []).append(float(gb_))
                        if _num(tot_) > 0:
                            lines["TOTAL"] = [float(tot_)]
                        if _num(aa_) > 0:
                            lines[f"{a_.strip()}|ACES"] = [float(aa_)]
                        if _num(ab_) > 0:
                            lines[f"{b_.strip()}|ACES"] = [float(ab_)]
                        venue = _blank(city) or ""
                        if venue and venue in TEN_VENUES:
                            venue = f"{venue}, {TEN_VENUES[venue][0]}"
                        progress(0.7, desc="Checking prices…")
                        books = ten_book_odds(tour_)
                        kal = ten_kalshi(tour_)
                        c = ten_predict(tour_, a_.strip(), b_.strip(), when=_blank(date), surface=surf,
                                        bo=None if bo_ == "Auto" else int(bo_),
                                        indoor=None if court == "Auto" else court == "Indoors", venue=venue,
                                        books=books, kalshi=kal, lines=lines)
                        # names typed by hand show as typed
                        c["a"], c["b"] = a_.strip(), b_.strip()
                    except Exception as err:  # noqa: BLE001
                        log_error("tennis match", err)
                        return err_html(f"❌ {err}"), gr.update()
                    _LAST["tennis"] = {"date": c["when"], "cards": [c], "errors": []}
                    return (f'<div class="se">{ten_render_card(c, True)}</div>',
                            gr.update(choices=_ten_choices([c]), value=[]))

                def save_tennis(chosen):
                    ch = _LAST.get("tennis_choices") or {}
                    if not chosen:
                        return "Tick at least one bet."
                    return "\n\n".join(ten_save(*ch[k]) for k in chosen if k in ch) or "Nothing to save — run it again."

                def tennis_status(force=False, progress=gr.Progress()):
                    if force:
                        for t_ in TEN_TOURS:
                            try:
                                ten_build(t_, progress=_ten_progress(progress), force=True)
                            except Exception as err:  # noqa: BLE001
                                _ten_note(f"results {t_}", False, str(err))
                    else:
                        for t_ in TEN_TOURS:
                            try:
                                ten_build(t_, progress=_ten_progress(progress))
                            except Exception as err:  # noqa: BLE001
                                _ten_note(f"results {t_}", False, str(err))
                    return ten_render_status()

                tgo.click(run_tennis, [ttours, tdate, tonly], [tout, tpick])
                t1go.click(run_tennis_one, [t1tour, t1a, t1b, t1surf, t1bo, t1in, t1city, t1ga, t1gb, t1tot, tdate, t1aa, t1ab],
                           [tout, tpick])
                tsave.click(save_tennis, tpick, tsave_msg)
                tstat_btn.click(tennis_status, None, tstat)
                tre_btn.click(lambda progress=gr.Progress(): tennis_status(True, progress), None, tstat)

            with gr.Tab("⚽ Soccer", id="soccer"):
                gr.HTML(_guide(["Press <b>Find soccer picks</b> — every Premier League, La Liga, Bundesliga, Serie A and "
                                "Ligue 1 game of the day with win/draw chances, fair odds, total goals and both-teams-to-score.",
                                "✅ = a price that pays more than it should (3%+ average return). Tick and save the ones you play.",
                                "Player props (shots, shots on target) are next on the list."]))
                with gr.Row():
                    slgs = gr.CheckboxGroup(list(SOC_LEAGUES), value=list(SOC_LEAGUES), label="Leagues")
                    sdate = gr.Textbox(label="Date (blank = today)", placeholder="2026-12-20")
                sgo = gr.Button("⚽ Find soccer picks", variant="primary")
                sout = gr.HTML()
                spick = gr.CheckboxGroup([], label="Bets to save (✅ first)")
                ssave = gr.Button("💾 Save ticked bets")
                ssave_msg = gr.Markdown()
                with gr.Accordion("Data check", open=False):
                    sst_btn = gr.Button("Show soccer data check")
                    sst = gr.HTML()

                def run_soccer(lgs_, date, progress=gr.Progress()):
                    if not lgs_:
                        return '<div class="se"><div class="banner amber">Pick at least one league.</div></div>', gr.update()
                    try:
                        bd = soc_board(_blank(date), leagues=tuple(lgs_),
                                       progress=lambda f, d="": progress(min(max(float(f), 0.0), 1.0), desc=d))
                    except Exception as err:  # noqa: BLE001
                        log_error("soccer board", err)
                        return err_html(f"❌ {err}"), gr.update(choices=[], value=[])
                    ch = {}
                    for c in bd["cards"]:
                        for b_ in c["bets"]:
                            if b_["ok"]:
                                ch["✅ " + soc_bet_key(c, b_)] = (c, b_)
                    for c in bd["cards"]:
                        for b_ in c["bets"]:
                            if not b_["ok"]:
                                ch[soc_bet_key(c, b_)] = (c, b_)
                    _LAST["soc_choices"] = ch
                    return soc_render_board(bd), gr.update(choices=list(ch), value=[])

                def save_soccer(chosen):
                    ch = _LAST.get("soc_choices") or {}
                    if not chosen:
                        return "Tick at least one bet."
                    return "\n\n".join(soc_save(*ch[k]) for k in chosen if k in ch) or "Nothing to save — run it again."

                sgo.click(run_soccer, [slgs, sdate], [sout, spick])
                ssave.click(save_soccer, spick, ssave_msg)
                sst_btn.click(soc_render_status, None, sst)

            with gr.Tab("📒 My picks", id="picks"):
                gr.HTML(_guide(["Before games: <b>⏱️ Pre-game check</b> re-checks today's picks for late news — "
                                "and rebuilds today's 2–6 pick slips if anything changed.",
                                "After games: <b>Grade finished picks</b> fills in results automatically.",
                                "The cards show your record, profit and which kinds of picks actually work."]))
                with gr.Row():
                    grade_btn = gr.Button("Grade finished picks", variant="primary")
                    pre_btn = gr.Button("⏱️ Pre-game check (picks + slips)")
                    refresh_btn = gr.Button("Refresh")
                pre_out = gr.HTML()
                pbox, ptxt = ladder_save_box()
                with gr.Accordion("📥 Add a ticket you already played", open=False):
                    gr.Markdown("Copy the legs off your Underdog ticket, one per line — any of these work:\n"
                                "`Ty Jerome Higher 21.5 Points` · `Josh Allen lower 245.5 passing yards` · "
                                "`NBA, Ty Jerome, PTS, 21.5, over`\n\n"
                                "It saves each leg as one of YOUR picks (graded automatically after the games) and "
                                "the ticket as an entry, so your record and the learning include it.")
                    tk_text = gr.Textbox(lines=6, label="Ticket legs (one per line)",
                                         placeholder="Ty Jerome Higher 21.5 Points\nJaren Jackson Jr. Lower 6.5 Rebounds")
                    with gr.Row():
                        tk_sport = gr.Dropdown(sports, value="NBA", label="Sport (if a line doesn't say)")
                        tk_date = gr.Textbox(label="Game date (blank = today)", placeholder="2026-12-02")
                        tk_type = gr.Radio(["power", "flex", "picks only"], value="power", label="Entry type",
                                           info="'picks only' = legs from several tickets at once (no stake/profit)")
                    with gr.Row():
                        tk_stake = gr.Number(label="Stake $", value=0)
                        tk_pay = gr.Number(label="Payout multiplier (blank = standard)", value=None)
                    tk_msg = gr.Markdown()
                    tk_btn = gr.Button("📥 Save this ticket", variant="primary")
                dash = gr.HTML()
                with gr.Accordion("All saved picks", open=False):
                    table = gr.Dataframe(interactive=False, wrap=True)
                with gr.Accordion("Fix or remove a pick", open=False):
                    with gr.Row():
                        fix_id = gr.Number(label="Pick #", precision=0)
                        fix_val = gr.Number(label="Actual stat (game picks: picked team's margin, or total)")
                    with gr.Row():
                        fix_btn = gr.Button("Set result")
                        del_btn = gr.Button("Delete pick")
                    fix_msg = gr.Markdown()
                with gr.Accordion("Full text report", open=False):
                    report_t = gr.Code(language=None, lines=24)
                with gr.Accordion("Backup / restore", open=False):
                    dl = gr.File(label="Download your pick log")
                    gr.Button("Make download").click(lambda: tracker_path() if os.path.exists(tracker_path()) else None,
                                                     None, dl)
                    up = gr.File(label="Restore a pick log (.csv)", file_types=[".csv"])
                    up_msg = gr.Markdown()
                grade_btn.click(do_grade, None, [dash, table, report_t])
                pre_btn.click(run_pregame, None, [pre_out, ptxt, pbox])
                refresh_btn.click(tracker_view, None, [dash, table, report_t])
                fix_btn.click(lambda i, v: set_result(i, v) if i is not None and v is not None else "Enter both.",
                              [fix_id, fix_val], fix_msg)
                del_btn.click(lambda i: delete_pick(i) if i is not None else "Enter a pick #.", fix_id, fix_msg)
                up.upload(restore, up, up_msg)
                def save_ticket(t, sp_, d, ty, st_, pay, progress=gr.Progress()):
                    try:
                        return import_ticket(t, sp_, _blank(d), ty, st_, pay or None,
                                             progress=lambda f, m_: progress(f, desc=m_))
                    except Exception as err:  # noqa: BLE001
                        return f"⚠️ Couldn't save: {str(err)[:200]}"
                tk_btn.click(lambda: "⏳ Saving — looking up each leg (can take a minute or two the first time)…",
                             None, tk_msg).then(
                    save_ticket, [tk_text, tk_sport, tk_date, tk_type, tk_stake, tk_pay], tk_msg).then(
                    tracker_view, None, [dash, table, report_t])

            with gr.Tab("🧪 Backtest", id="backtest"):
                gr.HTML(_guide(["This also runs by itself once a day — you don't have to press anything.",
                                "Press <b>Run backtest</b> to see the full season replay for a sport.",
                                "Above 52.4% on spreads/totals beats the sportsbook's cut."]))
                gr.Markdown("Replays the season day by day — the game model only knows games before each day — and "
                            "grades its picks against the **real closing lines** from the sportsbook. Free, no guessing.")
                with gr.Row():
                    tsport = gr.Dropdown(sports, value="NBA", label="Sport")
                    tlast = gr.Checkbox(value=False, label="Include last season (slower the first time)")
                    tstrict = gr.Dropdown(list(STRICTNESS), value="Normal", label="How picky")
                gobt = gr.Button("Run backtest", variant="primary")
                outt = gr.HTML()
                with gr.Accordion("Full text", open=False):
                    outt_t = gr.Code(language=None, lines=16)
                gr.Markdown("### Player props vs real Underdog lines")
                shadow_out = gr.HTML()
                gobt.click(run_backtest, [tsport, tlast, tstrict], [outt, outt_t])

            with gr.Tab("❓ Help", id="help"):
                gr.HTML('<div class="se"><div class="section">Everything explained in plain English</div>'
                        '<div class="sub">Tap a question to open it.</div></div>')
                for sec, qas in FAQ:
                    gr.HTML(f'<div class="se"><div class="section">{_e(sec)}</div></div>')
                    for q_, a_ in qas:
                        with gr.Accordion(q_, open=False):
                            gr.Markdown(a_)

            with gr.Tab("⚙️ Settings", id="settings"):
                gr.Markdown("### ✅ Data check")
                chk_btn = gr.Button("Check every data source")
                chk_out = gr.HTML()
                chk_btn.click(lambda: render_checks(run_checks()), None, chk_out)
                gr.Markdown("### 🧪 Daily automatic backtest")
                abt = gr.Checkbox(value=bool(st0.get("auto_backtest", True)),
                                  label="Once a day, grade yesterday's props, replay past props with today's math, and "
                                        "replay the season to tune confidence")
                abt_msg = gr.Markdown(lambda: AUTO_BT["msg"] or "")
                with gr.Row():
                    gr.Button("Run it now").click(lambda: auto_backtest(tuple(get_settings().get("warm_sports")
                                                                              or ["NBA", "NFL"]), force=True),
                                                  None, abt_msg)
                abt.change(_safe(lambda v: (save_settings(auto_backtest=bool(v)), "✅ Saved.")[1]), abt, abt_msg)
                gr.Markdown("### 🩺 Health check")
                gr.Markdown("Tests every data source, a real prop and game, saving, the backup and the background "
                            "jobs — by itself every morning around 9 AM Central. If something's wrong, copy the "
                            "report and send it to Claude.")
                hc_sum = gr.Markdown(lambda: (f"Last check {HEALTH['when']}: {HEALTH['summary']}" if HEALTH["when"]
                                              else "Not run yet today."))
                hc_text = gr.Textbox(label="Report (tap the copy icon, then paste it to Claude)", lines=10,
                                     value=lambda: HEALTH["report"], buttons=["copy"]) if "buttons" in inspect.signature(
                    gr.Textbox.__init__).parameters else gr.Textbox(
                    label="Report (select all and copy, then paste it to Claude)", lines=10,
                    value=lambda: HEALTH["report"], show_copy_button=True)
                hc_file = gr.File(label="Or download it", interactive=False)

                def run_health(progress=gr.Progress()):
                    progress(0.1, "Checking everything (a minute or two)…")
                    txt = self_test()
                    pth = os.path.join(data_dir(), "health_report.txt")
                    return f"Last check {HEALTH['when']}: {HEALTH['summary']}", txt, (pth if os.path.exists(pth) else None)
                gr.Button("🩺 Run health check now").click(run_health, None, [hc_sum, hc_text, hc_file])
                gr.Markdown("### 🔁 Automatic prop scans")
                ascan = gr.Checkbox(value=bool(st0.get("auto_scan", True)),
                                    label="Check Underdog's board on my own around 10 AM and 4 PM (Central) so every prop "
                                          "gets graded and learned from — no sportsbook credits used")
                ascan_sp = gr.CheckboxGroup(sports, value=st0.get("auto_scan_sports") or ["NBA", "NFL"],
                                            label="Sports to scan automatically")
                ascan_msg = gr.Markdown()
                ascan.change(_safe(lambda v: (save_settings(auto_scan=bool(v)), "✅ Saved.")[1]), ascan, ascan_msg)
                ascan_sp.change(_safe(lambda v: (save_settings(auto_scan_sports=list(v)), "✅ Saved.")[1]),
                                ascan_sp, ascan_msg)
                gr.Markdown("### 🎯 Game picks in Best bets")
                dml = gr.Checkbox(value=bool(st0.get("daily_ml", False)),
                                  label="Include moneyline picks (off by default — they lost money in real results)")
                dml_msg = gr.Markdown("Spreads and totals switch off by themselves when the last 30 days of graded "
                                      "picks for that sport fall under 52.4%, and come back on when they don't.")
                dml.change(_safe(lambda v: (save_settings(daily_ml=bool(v)), "✅ Saved.")[1]), dml, dml_msg)
                gr.Markdown("### 🎨 Theme color")
                with gr.Row():
                    preset = gr.Dropdown(list(THEME_PRESETS), value=next((k for k, v in THEME_PRESETS.items()
                                                                          if v == accent), None), label="Preset")
                    picker = gr.ColorPicker(value=accent, label="Or pick any color")
                theme_msg = gr.Markdown()
                preset.change(lambda k: THEME_PRESETS.get(k, accent), preset, picker)
                picker.change(_safe(save_theme), picker, theme_msg).then(None, picker, None, js=set_accent_js)
                gr.Markdown("Light/dark follows your phone or browser setting.")

                gr.Markdown("### 💵 Bankroll & limits")
                with gr.Row():
                    bank = gr.Number(label="Starting bankroll $", value=st0["bankroll"] or None)
                    maxpct = gr.Number(label="Max % per entry", value=st0["max_stake_pct"])
                    limit = gr.Number(label="Daily loss limit $ (0 = off)", value=st0["daily_loss_limit"] or None)
                same = gr.Checkbox(value=bool(st0["allow_same_game"]), label="Allow same-game legs in suggested entries")
                money_msg = gr.Markdown()
                gr.Button("Save").click(_safe(save_money), [bank, maxpct, limit, same], money_msg)
                gr.Markdown("Suggested stakes use a quarter of the Kelly amount, never more than your max %. "
                            "Your bankroll updates as entries settle.")

                gr.Markdown("### Underdog payouts")
                pay_box = gr.Textbox(label="Power payouts (legs:payout) — update if the app shows different numbers",
                                     value=payouts_text())
                pay_msg = gr.Markdown()
                gr.Button("Save payouts").click(_safe(set_power_payouts), pay_box, pay_msg)

                gr.Markdown("### 📈 Sportsbook odds (The Odds API)")
                gr.Markdown("Compares every strong prop and every game against ~10 real sportsbooks (vig removed). "
                            "**Free key:** the-odds-api.com → Get API key → free plan (500 credits a month). "
                            "Game lines cost 3 credits per sport (kept 6 h); a prop costs 1 credit per stat per game, "
                            "so Best bets only buys odds for its strongest picks, up to your limit below. "
                            "About 10 per run ≈ one run a day all month.")
                with gr.Row():
                    okey = gr.Textbox(label="Odds API key", type="password")
                    oper = gr.Number(label="Max credits per Best bets run",
                                     value=int(st0.get("odds_credits_per_run") or ODDS_CREDITS_PER_RUN))
                odds_msg = gr.Markdown(market_status)      # re-checked every time the page opens
                gr.Button("Save odds settings").click(_safe(save_odds), [okey, oper], odds_msg)
                gr.Markdown("**Sharp books:** Pinnacle, Circa, BetOnline, Novig and ProphetX count extra in every "
                            "consensus (⚡ on the cards). **Backfill** buys the books' odds from just before each game for "
                            "props the app already graded without them, so it can learn how much to trust the books vs "
                            "the model. Paid plans only · about 1 credit per game day + 10 per stat per game · stops at "
                            "the budget and always keeps 500 credits in reserve. A one-time catch-up — new props save "
                            "their odds automatically.")
                with gr.Row():
                    hbud = gr.Number(label="Backfill budget (credits)", value=HIST_BUDGET)
                    hbtn = gr.Button("⏪ Backfill sharp odds for graded props")
                hist_msg = gr.Markdown(lambda: blend_status())
                hbtn.click(_safe(lambda b, progress=gr.Progress(): backfill_sharp_odds(
                    b, progress=lambda f, d: progress(f, desc=d))), hbud, hist_msg)

                gr.Markdown("### College football key")
                key = gr.Textbox(label="Free key from collegefootballdata.com/key", type="password")
                key_msg = gr.Markdown(lambda: key_status("CFBD_API_KEY", "cfbd_key", "College football key"))
                gr.Button("Save key").click(_safe(lambda k: save_key(k) + "\n\n"
                                                  + key_status("CFBD_API_KEY", "cfbd_key", "College football key")),
                                            key, key_msg)

                if _sync_cfg():
                    gr.Markdown("### ☁️ Online backup (Hugging Face)")
                    sync_msg = gr.Markdown(f"Saving to **{_dataset_name()}** automatically.")
                    with gr.Row():
                        gr.Button("Save now").click(_safe(push_data), None, sync_msg)
                        gr.Button("Reload saved data").click(_safe(pull_data), None, sync_msg)
                        gr.Button("Test my token").click(_safe(check_hf_token), None, sync_msg)
                gr.Markdown("### 🔄 Updates")
                upd_msg = gr.Markdown(f"You're on version **{VERSION}**. Updates come from GitHub "
                                      f"(`{UPDATE_REPO}`) and never touch your picks or settings.")
                with gr.Row():
                    gr.Button("Check for updates").click(lambda: check_for_update()[1], None, upd_msg)
                    gr.Button("Install update", variant="primary").click(install_update, None, upd_msg)
                gr.Markdown("### Storage")
                store_box = gr.Code(label="Where your data lives", language=None, lines=8)
                with gr.Row():
                    gr.Button("Refresh").click(storage_report, None, store_box)
                    gr.Button("Clear today's downloads").click(lambda: clear_cache() + "\n\n" + storage_report(),
                                                               None, store_box)
                zip_file = gr.File(label="Backup (picks, entries, settings)")
                gr.Button("Make backup zip").click(backup_zip, None, zip_file)
                gr.Markdown("**Stats by sport:**\n\n" + "\n\n".join(f"**{k}:** {', '.join(v)}" for k, v in STATS.items()))
            with gr.Tab("☰ More", id="more"):
                gr.HTML('<div class="se"><div class="pg-title">More</div>'
                        '<div class="sub">Everything else Pythia does.</div></div>')
                more_btns = []
                for tid_, lbl_ in (("soccer", "⚽  Soccer — Premier League, La Liga, Bundesliga, Serie A, Ligue 1"),
                                   ("prop", "🔎  One prop — check any player prop"),
                                   ("entry", "🧩  Entry — rank your picks into the best entry"),
                                   ("games", "🏟️  Games — spreads, totals and moneylines"),
                                   ("backtest", "🧪  Backtest — how the model has really done"),
                                   ("help", "❓  Help — everything explained"),
                                   ("settings", "⚙️  Settings — keys, bankroll, theme, data check")):
                    more_btns.append((tid_, gr.Button(lbl_, elem_classes=["menu-item"])))

        # bottom navigation bar (the tab strip above is hidden — this is how you move around)
        with gr.Row(elem_id="pnav"):
            nav_btns = [(tid_, gr.Button(lbl_, elem_id=f"nav-{tid_}", elem_classes=["navb"]))
                        for tid_, lbl_ in (("slips", "⚡"), ("best", "⭐"), ("tennis", "🎾"), ("picks", "📒"),
                                           ("more", "☰"))]
        for tid_, b_ in nav_btns + more_btns:
            nav_to = "more" if (tid_, b_) in more_btns else tid_
            b_.click(lambda t=tid_: gr.Tabs(selected=t), None, main_tabs, queue=False,
                     js=f"() => {{ window.pyNav && window.pyNav('{nav_to}', '{tid_}'); }}")

        demo.load(tracker_view, None, [dash, table, report_t])
        demo.load(lambda: '<div class="se">' + _shadow_html() + "</div>", None, shadow_out)
        demo.load(storage_report, None, store_box)

        def update_notice():
            new, msg = check_for_update()
            return (f'<div class="se"><div class="banner blue">{_e(msg)} Go to Settings → Updates → '
                    'Install update.</div></div>') if new else ""
        demo.load(update_notice, None, update_banner)
        demo.load(hero_html, None, hero)

        def restore_best():
            """A page refresh rebuilds the screen — put the last Best bets results back on it."""
            saved = load_last_best()
            b = _LAST.get("best")
            if not b or saved is None:
                return "", gr.update(), gr.update(), gr.update(visible=False), gr.update(visible=False)
            note = (f'<div class="se"><div class="banner blue">Showing your last scan from '
                    f'{pd.Timestamp(saved).strftime("%-I:%M %p")}. Press <b>Find best bets</b> for fresh lines.'
                    '</div></div>')
            return (note + render_best(b), gr.update(choices=list(best_choices()), value=[]),
                    gr.update(choices=best_teams(b), value=[]), gr.update(visible=True), gr.update(visible=True))
        demo.load(restore_best, None, [outb, bpick, bteams, bres, bfilt])
        try:
            gr.Timer(15).tick(hero_html, None, hero)
        except Exception:  # noqa: BLE001
            pass
        demo.load(players_for, sport, player)

    pw = os.environ.get("APP_PASSWORD")
    if pw:
        launch_kw["auth"] = (os.environ.get("APP_USER", "me"), pw)
    if os.environ.get("SPACE_ID"):                      # hosted on Hugging Face
        # Server-side rendering (on by default on Spaces) leaves parts of the page blank in
        # Safari and on iPhone/iPad (the Best bets Sports/Date/How picky/slider row vanished).
        # The browser building the page itself fixes it and costs nothing noticeable.
        if "ssr_mode" in inspect.signature(gr.Blocks.launch).parameters:
            launch_kw["ssr_mode"] = False
        demo.queue().launch(server_name="0.0.0.0", server_port=7860, **launch_kw)
    else:
        demo.queue().launch(share=share, **launch_kw)
    return demo


# ============================================================ EXAMPLES ====
if __name__ == "__main__":
    try:
        import gradio  # noqa: F401
        _maybe_mount_drive()  # keeps your saved picks between Colab sessions
        launch_app()          # opens the point-and-click app + a phone link
    except ImportError:
        print("For the point-and-click app run:  !pip install gradio   then run this file again.")
        print("Or type commands, e.g.  analyze('NBA', 'Ty Jerome', 'PTS', 24.5)")
        print("Stats you can use:", STATS)

    # Typed commands still work in any cell:
    # analyze("NBA", "Ty Jerome", "PTS", 24.5)
    # team_picks("NBA")                         # every game today, best edges first
    # predict_game("NBA", "PHX", "LAC")         # one game, full breakdown + backtest
    # slate([{"sport": "NBA", "player": "Onyeka Okongwu", "stat": "REB", "line": 6.5},
    #        {"sport": "CBB", "player": "Some Guard", "stat": "PTS", "line": 15.5, "team": "Duke"}])
