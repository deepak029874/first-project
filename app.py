from flask import Flask, render_template, request, jsonify
import pyodbc
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from config import DATABASE_CONFIG, TAGS, CHART_TAGS, YIELD_TAGS, ENERGY_TAGS, MOTOR_TABLE,HISTORICAL_TAGS,PRODUCTION_TABLE, MOTOR_RUN_TAGS, MOTOR_FAULT_PREFIX

app = Flask(__name__)

def get_db_connection():
    conn_str = (
        f"DRIVER={{{DATABASE_CONFIG['driver']}}};"
        f"SERVER={DATABASE_CONFIG['server']};"
        f"DATABASE={DATABASE_CONFIG['database']};"
        f"UID={DATABASE_CONFIG['username']};"
        f"PWD={DATABASE_CONFIG['password']}"
    )
    return pyodbc.connect(conn_str)

def get_latest_value(table, column):
    if not column:
        return None
    query = f"""
    SELECT TOP 1 {column}
    FROM {table}
    ORDER BY [LocalTimestamp] DESC
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            row = cursor.fetchone()
            return row[0] if row and row[0] is not None else None
    except Exception as e:
        print(f"DB error ({column}): {e}")
        return None

def get_shift_times(now=None):
    if now is None:
        now = datetime.now(ZoneInfo("Asia/Kolkata"))
    hour = now.hour
    today = now.date()

    if 8 <= hour <= 19:
        current_start = datetime(today.year, today.month, today.day, 8, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
        current_end   = datetime(today.year, today.month, today.day, 19, 59, 59, tzinfo=ZoneInfo("Asia/Kolkata"))
        last_start    = datetime(today.year, today.month, today.day - 1, 20, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
        last_end      = datetime(today.year, today.month, today.day, 7, 59, 59, tzinfo=ZoneInfo("Asia/Kolkata"))
    else:
        current_start = datetime(today.year, today.month, today.day, 20, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
        if hour < 8:
            current_start -= timedelta(days=1)
        current_end = current_start + timedelta(hours=11, minutes=59, seconds=59)
        last_start  = current_start - timedelta(hours=12)
        last_end    = current_start - timedelta(seconds=1)

    return {
        'current': {'start': current_start, 'end': current_end},
        'last':    {'start': last_start,    'end': last_end}
    }

def get_shift_data(shift_start, shift_end):
    query = f"""
    SELECT 
        [LocalTimestamp],
        {CHART_TAGS['paddy_total']} AS paddy_tot,
        {CHART_TAGS['brown_rice']}  AS brown_rice,
        {CHART_TAGS['head_rice']}   AS head_rice
    FROM [FTOptix_DB].[dbo].[PRODUCTION & ENERGY]
    WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
    ORDER BY [LocalTimestamp] ASC
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (shift_start, shift_end))
            rows = cursor.fetchall()
            if not rows:
                return {'pie': [0,0,0,0], 'pie_labels': [], 'line_labels': [], 'line_data': []}

            last = rows[-1]
            paddy_tot  = last.paddy_tot or 0
            brown_rice = last.brown_rice or 0
            head_rice  = last.head_rice or 0

            husk        = paddy_tot - brown_rice
            broken_bran = brown_rice - head_rice
            pie_data    = [head_rice, brown_rice, husk, broken_bran]

            hourly = {}
            for row in rows:
                dt = row.LocalTimestamp
                hour_key = dt.replace(minute=0, second=0, microsecond=0)
                hourly[hour_key] = row.head_rice or 0

            sorted_hours = sorted(hourly.keys())
            labels = [t.strftime('%H:%M') for t in sorted_hours]
            hourly_head = [hourly[t] for t in sorted_hours]

            return {
                'pie': pie_data,
                'pie_labels': ['Head Rice', 'Brown Rice', 'Husk', 'Broken + Bran'],
                'line_labels': labels,
                'line_data': hourly_head
            }
    except Exception as e:
        print(f"Shift chart error: {e}")
        return {'pie': [0,0,0,0], 'pie_labels': [], 'line_labels': [], 'line_data': []}

def get_shift_values(start_dt, end_dt, columns, table='[FTOptix_DB].[dbo].[PRODUCTION & ENERGY]'):
    if not columns:
        return {col: {'end': None, 'start': None} for col in columns}

    query_template = """
    SELECT TOP 1 {cols}
    FROM {table}
    WHERE [LocalTimestamp] <= ?
    ORDER BY [LocalTimestamp] DESC
    """

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            # End value
            cursor.execute(query_template.format(cols=', '.join(columns), table=table), (end_dt,))
            end_row = cursor.fetchone()

            # Start value (or closest before)
            cursor.execute(query_template.format(cols=', '.join(columns), table=table), (start_dt,))
            start_row = cursor.fetchone()

            result = {}
            for i, col in enumerate(columns):
                result[col] = {
                    'end': end_row[i] if end_row else None,
                    'start': start_row[i] if start_row else None
                }
            return result
    except Exception as e:
        print(f"Shift values error: {e}")
        return {col: {'end': None, 'start': None} for col in columns}

def get_motor_fault_counts(shift_start, shift_end):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'dbo' 
              AND TABLE_NAME = 'MOTORS' 
              AND COLUMN_NAME LIKE '%Fault24HR'
            """)
            fault_cols = [row[0] for row in cursor.fetchall()]

        if not fault_cols:
            return {'total': 0, 'most_motor': 'None', 'most_count': 0}

        sum_cases = ', '.join([f"SUM(CASE WHEN [{col}] = 1 THEN 1 ELSE 0 END) AS [{col}]" for col in fault_cols])
        query = f"""
        SELECT 
            SUM(fault_sum) AS total_faults,
            {sum_cases}
        FROM (
            SELECT 
                {', '.join([f"[{col}]" for col in fault_cols])},
                ({" + ".join([f"[{col}]" for col in fault_cols])}) AS fault_sum
            FROM {MOTOR_TABLE}
            WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
        ) t
        """
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (shift_start, shift_end))
                row = cursor.fetchone()

                total = int(row[0]) if row[0] else 0
                per_motor = {}
                offset = 1
                for col in fault_cols:
                    count = int(row[offset]) if row[offset] else 0
                    motor_name = col.replace('Fault24HR', '').replace('.', '').strip()
                    if count > 0:
                        per_motor[motor_name] = count
                    offset += 1

                if not per_motor:
                    return {'total': total, 'most_motor': 'None', 'most_count': 0}

                most = max(per_motor.items(), key=lambda x: x[1])
                return {
                    'total': total,
                    'most_motor': most[0],
                    'most_count': most[1]
                }
        except Exception as e:
            print(f"Motor count query error: {e}")
            return {'total': 0, 'most_motor': 'None', 'most_count': 0}

    except Exception as e:
        print(f"Motor schema error: {e}")
        return {'total': 0, 'most_motor': 'None', 'most_count': 0}

@app.route('/')
@app.route('/dashboard')
def dashboard():
    # Live cards data
    live_data = {}
    for key, cfg in TAGS.items():
        if cfg['column'] is None:
            live_data[key] = {'value': 'No Tag', 'unit': '', 'label': cfg['label']}
        else:
            value = get_latest_value(cfg['table'], cfg['column'])
            if value is not None:
                live_data[key] = {
                    'value': cfg['format'].format(value),
                    'unit': cfg['unit'],
                    'label': cfg['label']
                }
            else:
                live_data[key] = {
                    'value': '—',
                    'unit': cfg['unit'],
                    'label': cfg['label']
                }

    # Shift times
    shifts = get_shift_times()

    # Chart data
    current_chart = get_shift_data(shifts['current']['start'], shifts['current']['end'])
    last_chart    = get_shift_data(shifts['last']['start'],    shifts['last']['end'])

    shift_info = {
        'current': {
            'name': 'Current Shift',
            'time_str': f"{shifts['current']['start'].strftime('%d-%b %H:%M')} – {shifts['current']['end'].strftime('%H:%M')}",
            **current_chart
        },
        'last': {
            'name': 'Last Completed Shift',
            'time_str': f"{shifts['last']['start'].strftime('%d-%b %H:%M')} – {shifts['last']['end'].strftime('%H:%M')}",
            **last_chart
        }
    }

    # Bottom cards (ROW 3) data for both shifts
    bottom_cards = {}
    for key in ['current', 'last']:
        s_start = shifts[key]['start']
        s_end   = shifts[key]['end']

        # Yield
        yield_vals = get_shift_values(s_start, s_end, [YIELD_TAGS['head_rice'], YIELD_TAGS['paddy_total']])
        head_end   = yield_vals[YIELD_TAGS['head_rice']]['end'] or 0
        paddy_end  = yield_vals[YIELD_TAGS['paddy_total']]['end'] or 1
        yield_pct  = round((head_end / paddy_end * 100), 1) if paddy_end > 0 else 0.0

        # KWh delta
        kwh_vals   = get_shift_values(s_start, s_end, [ENERGY_TAGS['kwh']])
        kwh_delta  = (kwh_vals[ENERGY_TAGS['kwh']]['end'] or 0) - (kwh_vals[ENERGY_TAGS['kwh']]['start'] or 0)
        kwh_delta  = max(0, round(kwh_delta))

        # kWh per ton
        head_start = yield_vals[YIELD_TAGS['head_rice']]['start'] or 0
        head_delta = head_end - head_start
        kwh_per_ton = round(kwh_delta / head_delta, 1) if head_delta > 0 else 0.0

        # Motors
        motor_info = get_motor_fault_counts(s_start, s_end)

        bottom_cards[key] = {
            'yield_pct': yield_pct,
            'kwh_consumption': kwh_delta,
            'kwh_per_ton': kwh_per_ton,
            'motor_total_faults': motor_info['total'],
            'motor_most': motor_info['most_motor'],
            'motor_most_count': motor_info['most_count']
        }

    return render_template('dashboard.html',
                           live_data=live_data,
                           shift_info=shift_info,
                           bottom_cards=bottom_cards)

# Other routes (keep as is)
@app.route('/historical')
def historical():
    return render_template('historical.html', title='Historical Analysis')

@app.route('/historical-data', methods=['POST'])
def historical_data():
    try:
        data = request.get_json()
        mode = data.get('mode', 'single')
        shift_type = data.get('shift', 'day')
        single_date = data.get('single_date')
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if not (mode == 'single' and single_date) and not (mode == 'range' and start_date and end_date):
            return jsonify({'error': 'Invalid filter parameters'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # Determine time range
        if mode == 'single' and single_date:
            dt = datetime.strptime(single_date, '%Y-%m-%d')
            if shift_type == 'day':
                start_dt = dt.replace(hour=8, minute=0, second=0)
                end_dt   = dt.replace(hour=19, minute=59, second=59)
                hour_filter = "DATEPART(hour, [LocalTimestamp]) BETWEEN 8 AND 19"
            else:
                start_dt = dt.replace(hour=20, minute=0, second=0)
                end_dt   = (dt + timedelta(days=1)).replace(hour=7, minute=59, second=59)
                hour_filter = "(DATEPART(hour, [LocalTimestamp]) >= 20 OR DATEPART(hour, [LocalTimestamp]) < 8)"
        else:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt   = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1) - timedelta(seconds=1)
            hour_filter = "1=1"  # no hour filter in range mode

        # ── Cards: Delta values (end - start) ───────────────────────────────────
        cards_query = f"""
        SELECT 
            MIN({HISTORICAL_TAGS['paddy_total']}) AS paddy_start,
            MAX({HISTORICAL_TAGS['paddy_total']}) AS paddy_end,
            MIN({HISTORICAL_TAGS['head_rice']}) AS head_start,
            MAX({HISTORICAL_TAGS['head_rice']}) AS head_end,
            MIN({HISTORICAL_TAGS['kwh']}) AS kwh_start,
            MAX({HISTORICAL_TAGS['kwh']}) AS kwh_end
        FROM {PRODUCTION_TABLE}
        WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
          AND ({hour_filter})
        """
        cursor.execute(cards_query, (start_dt, end_dt))
        cards_row = cursor.fetchone()

        paddy_delta = round((cards_row.paddy_end or 0.0) - (cards_row.paddy_start or 0.0), 2)
        head_rice_delta = round((cards_row.head_end or 0.0) - (cards_row.head_start or 0.0), 2)
        kwh_delta = round((cards_row.kwh_end or 0.0) - (cards_row.kwh_start or 0.0), 1)
        yield_pct = round((head_rice_delta / paddy_delta * 100), 1) if paddy_delta > 0 else 0.0

        cards = {
            'paddy_delta': paddy_delta,
            'head_rice_delta': head_rice_delta,
            'kwh_delta': kwh_delta,
            'yield_pct': yield_pct
        }

        # ── Bar & Line data (delta per hour/day) ────────────────────────────────
        if mode == 'single':
            # Hourly delta for shift
            group_by = "DATEPART(hour, [LocalTimestamp])"
            order_by = "DATEPART(hour, [LocalTimestamp])"
            label_expr = "DATEPART(hour, [LocalTimestamp])"
            hour_filter_single = hour_filter  # already set
        else:
            # Daily delta for range
            group_by = "CONVERT(date, [LocalTimestamp])"
            order_by = "CONVERT(date, [LocalTimestamp])"
            label_expr = "CONVERT(varchar, CONVERT(date, [LocalTimestamp]), 106)"
            hour_filter_single = "1=1"

        delta_query = f"""
        SELECT 
            {label_expr} AS label,
            MAX({HISTORICAL_TAGS['paddy_total']}) - MIN({HISTORICAL_TAGS['paddy_total']}) AS paddy_delta,
            MAX({HISTORICAL_TAGS['head_rice']}) - MIN({HISTORICAL_TAGS['head_rice']}) AS head_rice_delta
        FROM {PRODUCTION_TABLE}
        WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
          AND ({hour_filter_single})
        GROUP BY {group_by}
        ORDER BY {order_by} ASC
        """
        cursor.execute(delta_query, (start_dt, end_dt))
        delta_rows = cursor.fetchall()

        labels = []
        paddy_delta_data = []
        head_rice_delta_data = []
        yield_pct_data = []

        for row in delta_rows:
            label = row.label if mode == 'range' else f"{row.label:02d}:00"
            labels.append(label)

            paddy_d = row.paddy_delta or 0.0
            head_d = row.head_rice_delta or 0.0
            yield_d = round((head_d / paddy_d * 100), 1) if paddy_d > 0 else 0.0

            paddy_delta_data.append(round(paddy_d, 2))
            head_rice_delta_data.append(round(head_d, 2))
            yield_pct_data.append(yield_d)

        bar_data = {
            'labels': labels,
            'paddy_delta': paddy_delta_data,
            'head_rice_delta': head_rice_delta_data
        }
        line_data = {
            'labels': labels,
            'yield_pct': yield_pct_data
        }

        conn.close()

        return jsonify({
            'cards': cards,
            'bar': bar_data,
            'line': line_data
        })

    except Exception as e:
        print(f"Historical data error: {str(e)}")
        return jsonify({'error': str(e)}), 500





@app.route('/motor')
def motor():
    return render_template('motor.html', title='Motor Analysis')

@app.route('/motor-data', methods=['POST'])
def motor_data():
    try:
        data = request.get_json()
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if not start_date or not end_date:
            return jsonify({'error': 'Dates are required'}), 400

        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt   = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1) - timedelta(seconds=1)

        conn = get_db_connection()
        cursor = conn.cursor()

        # ── Discover BOTH Fault and StartStop columns ────────────────────────────
        cursor.execute(f"""
        SELECT COLUMN_NAME 
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_SCHEMA = 'dbo' 
          AND TABLE_NAME = 'MOTORS' 
          AND (COLUMN_NAME LIKE '%Fault24HR' OR COLUMN_NAME LIKE '%StartStop24HR')
        """)
        fault_cols = [row[0] for row in cursor.fetchall()]

        print("Discovered columns (Fault & StartStop):", fault_cols)  # debug

        if not fault_cols:
            print("Warning: No Fault or StartStop columns found")
            return jsonify({'pareto': {'labels': [], 'counts': [], 'cumulative': []}, 'utilization': []})

        # Fault Pareto (only Fault columns for count)
        fault_only_cols = [col for col in fault_cols if 'Fault24HR' in col]
        sum_cases = ', '.join([f"SUM(CASE WHEN [{col}] = 1 THEN 1 ELSE 0 END) AS [{col}]" for col in fault_only_cols])
        fault_query = f"""
        SELECT {sum_cases}
        FROM {MOTOR_TABLE}
        WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
        """
        cursor.execute(fault_query, (start_dt, end_dt))
        fault_row = cursor.fetchone()

        fault_counts = {}
        for i, col in enumerate(fault_only_cols):
            count = int(fault_row[i] or 0)
            motor_name = col.replace('.Fault24HR', '').replace('_Fault24HR', '').strip()
            if count > 0:
                fault_counts[motor_name] = count

        sorted_faults = sorted(fault_counts.items(), key=lambda x: x[1], reverse=True)[:20]
        labels = [m[0] for m in sorted_faults]
        counts = [m[1] for m in sorted_faults]

        total_faults_top20 = sum(counts)
        cumulative = []
        running = 0
        for c in counts:
            running += c
            cumulative.append(round((running / total_faults_top20 * 100), 1) if total_faults_top20 > 0 else 0)

        # ── Utilization & Performance Table ──────────────────────────────────────
        total_calendar_hours = (end_dt - start_dt).total_seconds() / 3600

        util_rows = []
        for motor_id, run_col in MOTOR_RUN_TAGS.items():
            # Running hours (MAX in range)
            cursor.execute(f"""
            SELECT MAX({run_col}) AS max_run_min
            FROM {MOTOR_TABLE}
            WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
            """, (start_dt, end_dt))
            run_row = cursor.fetchone()
            max_run_min = run_row.max_run_min or 0.0
            total_run_hours = round(max_run_min / 60.0, 1) if max_run_min > 0 else 0.0

            util_pct = round((total_run_hours / total_calendar_hours) * 100, 1) if total_calendar_hours > 0 else 0.0

            # Fault count
            fault_col = f"{motor_id}.Fault24HR"
            fault_count = 0
            if fault_col in fault_cols:
                cursor.execute(f"""
                SELECT SUM(CASE WHEN [{fault_col}] = 1 THEN 1 ELSE 0 END) AS fcnt
                FROM {MOTOR_TABLE}
                WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
                """, (start_dt, end_dt))
                f_row = cursor.fetchone()
                fault_count = int(f_row.fcnt or 0)

            # Start/Stop count
            ss_col = f"{motor_id}_StartStop24HR"
            ss_count = 0
            if ss_col in fault_cols:
                cursor.execute(f"""
                SELECT SUM(CASE WHEN [{ss_col}] = 1 THEN 1 ELSE 0 END) AS sscnt
                FROM {MOTOR_TABLE}
                WHERE [LocalTimestamp] >= ? AND [LocalTimestamp] <= ?
                """, (start_dt, end_dt))
                ss_row = cursor.fetchone()
                ss_count = int(ss_row.sscnt or 0)
                print(f"Motor {motor_id}: ss_col = {ss_col}, count = {ss_count}")  # debug
            else:
                print(f"Warning: StartStop column not found for {motor_id}: {ss_col}")

            # MTBF
            mtbf = round(total_run_hours / fault_count, 1) if fault_count > 0 else round(total_run_hours, 1)

            util_rows.append({
                'motor': f"Motor-{motor_id}",
                'util_pct': util_pct,
                'mtbf': mtbf,
                'start_stop_count': ss_count,
                'fault_count': fault_count,
                'run_hours': round(total_run_hours, 1)
            })

        conn.close()

        return jsonify({
            'pareto': {'labels': labels, 'counts': counts, 'cumulative': cumulative},
            'utilization': util_rows
        })

    except Exception as e:
        print(f"Motor data error: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
  
