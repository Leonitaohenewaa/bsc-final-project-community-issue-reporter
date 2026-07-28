from flask import Flask, jsonify, request
from datetime import datetime, timezone
import db
from validators import (
    validate_create,
    validate_update,
    ValidationError,
    ALLOWED_CATEGORIES,
    ALLOWED_STATUSES,
    ALLOWED_PRIORITIES,
)

app = Flask(__name__)

db.init_db()


@app.errorhandler(ValidationError)
def handle_validation_error(err):
    return jsonify({
        'error': 'ValidationError',
        'message': err.message,
        'field': err.field
    }), 400


@app.get('/')
def home():
    return jsonify({
        'message': 'Welcome to the Community Issue Reporter API'
    })


@app.get('/health')
def health():
    return jsonify({
        'data': {'status': 'ok'},
        'message': 'Server is running'
    }), 200


@app.post('/issues')
def create_issue():
    data = request.get_json(silent=True)
    if data is None:
        raise ValidationError('Request body must be valid JSON')

    validate_create(data)

    issue_id = db.execute_db(
        '''
        INSERT INTO issues 
        (title, description, category, location, status, priority)
        VALUES (?, ?, ?, ?, ?, ?)
        ''',
        (
            data['title'],
            data['description'],
            data['category'],
            data['location'],
            data.get('status', 'reported'),
            data.get('priority', 'medium'),
        ),
    )

    issue = db.query_db(
        'SELECT * FROM issues WHERE id = ?',
        (issue_id,),
        one=True
    )

    return jsonify({
        'data': issue,
        'message': 'Issue created successfully'
    }), 201


@app.get('/issues')
def list_issues():
    query = 'SELECT * FROM issues WHERE 1=1'
    args = []

    filters = {
        'category': ALLOWED_CATEGORIES,
        'status': ALLOWED_STATUSES,
        'priority': ALLOWED_PRIORITIES
    }

    for field, allowed in filters.items():
        value = request.args.get(field)

        if value:
            if value not in allowed:
                raise ValidationError(
                    f'Unsupported {field} filter',
                    field
                )

            query += f' AND {field} = ?'
            args.append(value)

    issues = db.query_db(query, tuple(args))

    return jsonify({
        'data': issues,
        'message': 'Issues retrieved successfully'
    }), 200


@app.get('/issues/<int:issue_id>')
def get_issue(issue_id):
    issue = db.query_db(
        'SELECT * FROM issues WHERE id = ?',
        (issue_id,),
        one=True
    )

    if issue is None:
        return jsonify({
            'error': 'NotFound',
            'message': f'Issue with id {issue_id} does not exist'
        }), 404

    return jsonify({
        'data': issue,
        'message': 'Issue retrieved successfully'
    }), 200


@app.patch('/issues/<int:issue_id>')
def update_issue(issue_id):
    issue = db.query_db(
        'SELECT * FROM issues WHERE id = ?',
        (issue_id,),
        one=True
    )

    if issue is None:
        return jsonify({
            'error': 'NotFound',
            'message': f'Issue with id {issue_id} does not exist'
        }), 404

    data = request.get_json(silent=True)
    if data is None:
        raise ValidationError('Request body must be valid JSON')

    validate_update(data)

    set_clause = ', '.join(f'{field} = ?' for field in data)
    values = list(data.values()) + \
        [datetime.now(timezone.utc).isoformat(), issue_id]

    db.execute_db(
        f'UPDATE issues SET {set_clause}, updated_at = ? WHERE id = ?',
        tuple(values)
    )

    updated_issue = db.query_db(
        'SELECT * FROM issues WHERE id = ?',
        (issue_id,),
        one=True
    )

    return jsonify({
        'data': updated_issue,
        'message': 'Issue updated successfully'
    }), 200


@app.delete('/issues/<int:issue_id>')
def delete_issue(issue_id):
    issue = db.query_db(
        'SELECT * FROM issues WHERE id = ?',
        (issue_id,),
        one=True
    )

    if issue is None:
        return jsonify({
            'error': 'NotFound',
            'message': f'Issue with id {issue_id} does not exist'
        }), 404

    db.execute_db('DELETE FROM issues WHERE id = ?', (issue_id,))

    return jsonify({
        'message': f'Issue with id {issue_id} deleted successfully'
    }), 200


if __name__ == '__main__':
    app.run(debug=True)
