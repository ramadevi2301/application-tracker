import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    conn = get_db()
    status_filter = request.args.get('status', '')
    if status_filter:
        apps = conn.execute(
            'SELECT * FROM applications WHERE status=? ORDER BY date_applied DESC',
            (status_filter,)
        ).fetchall()
    else:
        apps = conn.execute(
            'SELECT * FROM applications ORDER BY date_applied DESC'
        ).fetchall()

    total = conn.execute('SELECT COUNT(*) FROM applications').fetchone()[0]
    interviews = conn.execute("SELECT COUNT(*) FROM applications WHERE status='Interview'").fetchone()[0]
    offers = conn.execute("SELECT COUNT(*) FROM applications WHERE status='Offer'").fetchone()[0]
    rejected = conn.execute("SELECT COUNT(*) FROM applications WHERE status='Rejected'").fetchone()[0]
    conn.close()

    return render_template('index.html', apps=apps, total=total,
                            interviews=interviews, offers=offers, rejected=rejected)

@app.route('/add', methods=['GET', 'POST'])
def add_app():
    if request.method == 'POST':
        conn = get_db()
        conn.execute(
            '''INSERT INTO applications
               (company, role, status, date_applied, interview_date, interview_round, offer_date, offer_details, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                request.form['company'],
                request.form['role'],
                request.form['status'],
                request.form['date_applied'],
                request.form.get('interview_date', ''),
                request.form.get('interview_round', ''),
                request.form.get('offer_date', ''),
                request.form.get('offer_details', ''),
                request.form.get('notes', '')
            )
        )
        conn.commit()
        conn.close()
        return redirect(url_for('home'))
    return render_template('add_app.html', app=None)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_app(id):
    conn = get_db()
    if request.method == 'POST':
        conn.execute(
            '''UPDATE applications SET
               company=?, role=?, status=?, date_applied=?,
               interview_date=?, interview_round=?, offer_date=?, offer_details=?, notes=?
               WHERE id=?''',
            (
                request.form['company'],
                request.form['role'],
                request.form['status'],
                request.form['date_applied'],
                request.form.get('interview_date', ''),
                request.form.get('interview_round', ''),
                request.form.get('offer_date', ''),
                request.form.get('offer_details', ''),
                request.form.get('notes', ''),
                id
            )
        )
        conn.commit()
        conn.close()
        return redirect(url_for('home'))
    app_row = conn.execute('SELECT * FROM applications WHERE id=?', (id,)).fetchone()
    conn.close()
    return render_template('add_app.html', app=app_row)

@app.route('/delete/<int:id>')
def delete_app(id):
    conn = get_db()
    conn.execute('DELETE FROM applications WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

@app.route('/api/applications')
def api_applications():
    conn = get_db()
    apps = conn.execute('SELECT * FROM applications').fetchall()
    conn.close()
    return jsonify([dict(a) for a in apps])

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)