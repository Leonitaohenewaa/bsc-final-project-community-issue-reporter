import os
from flask import Flask, jsonify, request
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
    body = {'error': 'ValidationError', 'message': err.message}
    if err.field is not None:
        body['field'] = err.field
    return jsonify(body), 400


@app.errorhandler(404)
def handle_not_found(err):
    return jsonify({
        'error': 'NotFound',
        'message': 'The requested resource was not found'
    }), 404


@app.errorhandler(405)
def handle_method_not_allowed(err):
    return jsonify({
        'error': 'MethodNotAllowed',
        'message': 'That HTTP method is not supported on this route'
    }), 405


@app.errorhandler(500)
def handle_internal_error(err):
    return jsonify({
        'error': 'InternalServerError',
        'message': 'An unexpected server error occurred'
    }), 500


@app.errorhandler(Exception)
def handle_unexpected_error(err):
    app.logger.exception(err)
    return jsonify({
        'error': 'InternalServerError',
        'message': 'An unexpected server error occurred'
    }), 500


def not_found_issue(issue_id):
    return jsonify({
        'error': 'NotFound',
        'message': f'Issue with id {issue_id} does not exist'
    }), 404


@app.get('/')
def home():
    return jsonify({
        'data': None,
        'message': 'Welcome to the Community Issue Reporter API'
    }), 200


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
        return not_found_issue(issue_id)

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
        return not_found_issue(issue_id)

    data = request.get_json(silent=True)

    if data is None:
        raise ValidationError('Request body must be valid JSON')

    validate_update(data)

    set_clause = ', '.join(f'{field} = ?' for field in data)
    values = list(data.values()) + [issue_id]

    db.execute_db(
        f'''
        UPDATE issues
        SET {set_clause},
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        ''',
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
        return not_found_issue(issue_id)

    db.execute_db('DELETE FROM issues WHERE id = ?', (issue_id,))

    return jsonify({
        'data': None,
        'message': f'Issue with id {issue_id} deleted successfully'
    }), 200


if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')
