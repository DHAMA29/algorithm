import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

DB_PATH = 'trading_bot.db'

def init_db():
    """Initialize database schema"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Trades history table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pair TEXT NOT NULL,
        direction TEXT NOT NULL,
        entry_price REAL NOT NULL,
        exit_price REAL,
        entry_time TEXT NOT NULL,
        exit_time TEXT,
        leverage REAL NOT NULL,
        capital REAL NOT NULL,
        rsi REAL,
        macd_histogram REAL,
        volume_spike REAL,
        confluence INTEGER,
        score INTEGER,
        signal_strength REAL,
        ml_probability REAL,
        exit_reason TEXT,
        pnl REAL,
        pnl_percent REAL,
        status TEXT DEFAULT 'open',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # ML model performance table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ml_performance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_version INTEGER,
        total_trades INTEGER,
        wins INTEGER,
        losses INTEGER,
        win_rate REAL,
        avg_pnl REAL,
        total_pnl REAL,
        accuracy_score REAL,
        parameters TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Signal statistics table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS signal_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        signal_type TEXT,
        confluence_level INTEGER,
        sample_size INTEGER,
        win_count INTEGER,
        loss_count INTEGER,
        win_rate REAL,
        avg_pnl REAL,
        best_pnl REAL,
        worst_pnl REAL,
        accuracy REAL,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Daily statistics
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS daily_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT UNIQUE,
        trades_count INTEGER,
        wins INTEGER,
        losses INTEGER,
        total_pnl REAL,
        daily_return_percent REAL,
        max_drawdown REAL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()

def log_trade(trade_data: Dict) -> int:
    """Log a trade to database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO trades (
        pair, direction, entry_price, entry_time, leverage, capital,
        rsi, macd_histogram, volume_spike, confluence, score, 
        signal_strength, ml_probability, status
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        trade_data['pair'],
        trade_data['direction'],
        trade_data['entry_price'],
        trade_data['entry_time'],
        trade_data['leverage'],
        trade_data['capital'],
        trade_data.get('rsi'),
        trade_data.get('macd_histogram'),
        trade_data.get('volume_spike'),
        trade_data.get('confluence'),
        trade_data.get('score'),
        trade_data.get('signal_strength'),
        trade_data.get('ml_probability'),
        'open'
    ))
    
    trade_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return trade_id

def close_trade(trade_id: int, exit_data: Dict):
    """Close a trade and update database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
    UPDATE trades 
    SET exit_price = ?, exit_time = ?, exit_reason = ?, 
        pnl = ?, pnl_percent = ?, status = 'closed'
    WHERE id = ?
    ''', (
        exit_data['exit_price'],
        exit_data['exit_time'],
        exit_data['reason'],
        exit_data['pnl'],
        exit_data['pnl_percent'],
        trade_id
    ))
    
    conn.commit()
    conn.close()

def get_trades_history(limit: int = None, status: str = None) -> List[Dict]:
    """Fetch trades history"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if status:
        query = 'SELECT * FROM trades WHERE status = ? ORDER BY entry_time DESC'
        cursor.execute(query, (status,))
    else:
        query = 'SELECT * FROM trades ORDER BY entry_time DESC'
        cursor.execute(query)
    
    if limit:
        rows = cursor.fetchmany(limit)
    else:
        rows = cursor.fetchall()
    
    conn.close()
    return rows

def update_signal_stats(stats_data: Dict):
    """Update signal statistics"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT OR REPLACE INTO signal_stats (
        signal_type, confluence_level, sample_size, win_count, 
        loss_count, win_rate, avg_pnl, best_pnl, worst_pnl, accuracy
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        stats_data['signal_type'],
        stats_data['confluence_level'],
        stats_data['sample_size'],
        stats_data['wins'],
        stats_data['losses'],
        stats_data['win_rate'],
        stats_data['avg_pnl'],
        stats_data['best_pnl'],
        stats_data['worst_pnl'],
        stats_data['accuracy']
    ))
    
    conn.commit()
    conn.close()

def log_ml_performance(perf_data: Dict):
    """Log ML model performance"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO ml_performance (
        model_version, total_trades, wins, losses, win_rate,
        avg_pnl, total_pnl, accuracy_score, parameters
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        perf_data['version'],
        perf_data['total_trades'],
        perf_data['wins'],
        perf_data['losses'],
        perf_data['win_rate'],
        perf_data['avg_pnl'],
        perf_data['total_pnl'],
        perf_data['accuracy'],
        json.dumps(perf_data['parameters'])
    ))
    
    conn.commit()
    conn.close()

def get_daily_stats(date: str = None) -> Dict:
    """Get daily trading statistics"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if not date:
        date = datetime.now().strftime('%Y-%m-%d')
    
    cursor.execute('SELECT * FROM daily_stats WHERE date = ?', (date,))
    row = cursor.fetchone()
    conn.close()
    
    return row if row else None
