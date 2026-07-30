ALLOWED_CATEGORIES = {
    'roads',
    'sanitation',
    'water',
    'electricity',
    'safety',
    'other',
}

ALLOWED_STATUSES = {
    'reported',
    'in_progress',
    'resolved',
}

ALLOWED_PRIORITIES = {
    'low',
    'medium',
    'high',
}

REQUIRED_FIELDS = [
    'title',
    'description',
    'category',
    'location',
]

EDITABLE_FIELDS = [
    'title',
    'description',
    'category',
    'location',
    'status',
    'priority',
]


class ValidationError(Exception):
    def __init__(self, message, field=None):
        self.message = message
        self.field = field
        super().__init__(message)


def validate_create(data):
    if not isinstance(data, dict):
        raise ValidationError('Request body must be a JSON object')

    allowed_fields = set(REQUIRED_FIELDS) | {
        'status',
        'priority',
    }

    for field in data:
        if field not in allowed_fields:
            raise ValidationError(
                f'{field} is not a supported field',
                field,
            )

    for field in REQUIRED_FIELDS:
        if field not in data:
            raise ValidationError(
                f'{field} is required',
                field,
            )

        _validate_string(data[field], field)

    _validate_length(data['title'], 'title', 3, 100)
    _validate_length(data['description'], 'description', 10, 1000)
    _validate_length(data['location'], 'location', 3, 150)

    _validate_choice(
        data['category'],
        'category',
        ALLOWED_CATEGORIES,
    )

    if 'status' in data:
        _validate_choice(
            data['status'],
            'status',
            ALLOWED_STATUSES,
        )

    if 'priority' in data:
        _validate_choice(
            data['priority'],
            'priority',
            ALLOWED_PRIORITIES,
        )

    return data


def validate_update(data):
    if not isinstance(data, dict) or not data:
        raise ValidationError('Update body cannot be empty')

    for field in data:
        if field not in EDITABLE_FIELDS:
            raise ValidationError(
                f'{field} is not an editable field',
                field,
            )

    if 'title' in data:
        _validate_length(data['title'], 'title', 3, 100)

    if 'description' in data:
        _validate_length(
            data['description'],
            'description',
            10,
            1000,
        )

    if 'location' in data:
        _validate_length(
            data['location'],
            'location',
            3,
            150,
        )

    if 'category' in data:
        _validate_choice(
            data['category'],
            'category',
            ALLOWED_CATEGORIES,
        )

    if 'status' in data:
        _validate_choice(
            data['status'],
            'status',
            ALLOWED_STATUSES,
        )

    if 'priority' in data:
        _validate_choice(
            data['priority'],
            'priority',
            ALLOWED_PRIORITIES,
        )

    return data


def _validate_string(value, field):
    if not isinstance(value, str):
        raise ValidationError(
            f'{field} must be a string',
            field,
        )

    value = value.strip()

    if not value:
        raise ValidationError(
            f'{field} is required',
            field,
        )

    return value


def _validate_length(value, field, min_len, max_len):
    value = _validate_string(value, field)

    if not (min_len <= len(value) <= max_len):
        raise ValidationError(
            f'{field} must be between {min_len} and {max_len} characters',
            field,
        )


def _validate_choice(value, field, allowed):
    value = _validate_string(value, field)

    if value not in allowed:
        raise ValidationError(
            f'{field} must be one of the supported values',
            field,
        )
