"""
Centralized error codes for the application.

This module defines all error codes used across the application to ensure consistency.
Each error code should be documented with its purpose and usage.
"""

# Authentication related errors (2xxx)
AUTH = {
    # 20xx - Authentication errors
    'INVALID_CREDENTIALS': '2001',
    'ACCOUNT_DISABLED': '2002',
    'TOKEN_EXPIRED': '2003',
    'TOKEN_INVALID': '2004',
    'REFRESH_TOKEN_INVALID': '2005',
    'AUTH_HEADER_MISSING': '2006',
}

# User related errors (3xxx)
USER = {
    # 30xx - User errors
    'NOT_FOUND': '3001',
    'ALREADY_EXISTS': '3002',
    'INACTIVE': '3003',
    'PASSWORD_MISMATCH': '3004',
    'ACCOUNT_LOCKED': '3005',
    'EMAIL_NOT_VERIFIED': '3006',
}

# Validation errors (4xxx)
VALIDATION = {
    # 40xx - Validation errors
    'INVALID_INPUT': '4001',
    'MISSING_FIELD': '4002',
    'INVALID_FORMAT': '4003',
    'INVALID_EMAIL': '4004',
    'INVALID_PHONE': '4005',
    'FIELD_TOO_LONG': '4006',
    'FIELD_TOO_SHORT': '4007',
    "INVALID_OTP": "4008",
    "INVALID_TOKEN": "4009",
}

# System errors (5xxx)
SYSTEM = {
    # 50xx - System errors
    'INTERNAL_ERROR': '5001',
    'SERVICE_UNAVAILABLE': '5002',
    'MAINTENANCE_MODE': '5003',
    'DATABASE_ERROR': '5004',
    'EXTERNAL_SERVICE_ERROR': '5005',
}

# Permission errors (6xxx)
PERMISSION = {
    # 60xx - Permission errors
    'DENIED': '6001',
    'INSUFFICIENT_PRIVILEGES': '6002',
    'UNAUTHORIZED_ACCESS': '6003',
    'RESOURCE_OWNERSHIP_REQUIRED': '6004',
    'IP_NOT_ALLOWED': '6005',
}

# API errors (7xxx)
API = {
    # 70xx - API errors
    'RATE_LIMIT_EXCEEDED': '7001',
    'INVALID_REQUEST': '7002',
    'METHOD_NOT_ALLOWED': '7003',
    'NOT_ACCEPTABLE': '7004',
    'UNSUPPORTED_MEDIA_TYPE': '7005',
    'TOO_MANY_REQUESTS': '7006',
}

# Business logic errors (8xxx)
BUSINESS = {
    # 80xx - Business logic errors
    'RESOURCE_CONFLICT': '8001',
    'OPERATION_NOT_ALLOWED': '8002',
    'QUOTA_EXCEEDED': '8003',
    'INVALID_STATE': '8004',
    'BUSINESS_RULE_VIOLATION': '8005',
}

def get_error_message(error_code: str) -> str:
    """
    Get a human-readable error message for the given error code.
    
    Args:
        error_code: The error code to get the message for
        
    Returns:
        str: Human-readable error message
    """
    error_messages = {
        
        # Authentication errors (20xx)
        AUTH['INVALID_CREDENTIALS']: 'Invalid authentication credentials provided.',
        AUTH['ACCOUNT_DISABLED']: 'User account is disabled.',
        AUTH['TOKEN_EXPIRED']: 'Authentication token has expired.',
        AUTH['TOKEN_INVALID']: 'Invalid authentication token.',
        AUTH['REFRESH_TOKEN_INVALID']: 'Invalid refresh token.',
        AUTH['AUTH_HEADER_MISSING']: 'Authentication header is missing.',
        
        # User errors (30xx)
        USER['NOT_FOUND']: 'User not found.',
        USER['ALREADY_EXISTS']: 'User with this identifier already exists.',
        USER['INACTIVE']: 'User account is not active.',
        USER['PASSWORD_MISMATCH']: 'Incorrect password provided.',
        USER['ACCOUNT_LOCKED']: 'User account is locked due to too many failed login attempts.',
        USER['EMAIL_NOT_VERIFIED']: 'Email address is not verified.',
        
        # Validation errors (40xx)
        VALIDATION['INVALID_INPUT']: 'The provided input is invalid.',
        VALIDATION['MISSING_FIELD']: 'A required field is missing.',
        VALIDATION['INVALID_FORMAT']: 'The provided data format is invalid.',
        VALIDATION['INVALID_EMAIL']: 'Please provide a valid email address.',
        VALIDATION['INVALID_PHONE']: 'Please provide a valid phone number.',
        VALIDATION['FIELD_TOO_LONG']: 'The provided value is too long.',
        VALIDATION['FIELD_TOO_SHORT']: 'The provided value is too short.',
        VALIDATION['INVALID_OTP']: 'The provided OTP is invalid or has expired.',
        VALIDATION['INVALID_TOKEN']: 'The provided token is invalid or has expired.',
        
        # System errors (50xx)
        SYSTEM['INTERNAL_ERROR']: 'An internal server error occurred. Please try again later.',
        SYSTEM['SERVICE_UNAVAILABLE']: 'The service is currently unavailable. Please try again later.',
        SYSTEM['MAINTENANCE_MODE']: 'The service is currently under maintenance. Please try again later.',
        SYSTEM['DATABASE_ERROR']: 'A database error occurred. Please try again later.',
        SYSTEM['EXTERNAL_SERVICE_ERROR']: 'An error occurred with an external service. Please try again later.',
        
        # Permission errors (60xx)
        PERMISSION['DENIED']: 'You do not have permission to perform this action.',
        PERMISSION['INSUFFICIENT_PRIVILEGES']: 'Your account does not have sufficient privileges for this action.',
        PERMISSION['UNAUTHORIZED_ACCESS']: 'Unauthorized access attempt.',
        PERMISSION['RESOURCE_OWNERSHIP_REQUIRED']: 'You must be the owner of this resource to perform this action.',
        PERMISSION['IP_NOT_ALLOWED']: 'Access from your IP address is not allowed.',
        
        # API errors (70xx)
        API['RATE_LIMIT_EXCEEDED']: 'Rate limit exceeded. Please try again later.',
        API['INVALID_REQUEST']: 'The request is invalid or malformed.',
        API['METHOD_NOT_ALLOWED']: 'The requested method is not allowed for this endpoint.',
        API['NOT_ACCEPTABLE']: 'The requested content type is not supported.',
        API['UNSUPPORTED_MEDIA_TYPE']: 'The request entity has a media type which is not supported.',
        API['TOO_MANY_REQUESTS']: 'Too many requests. Please try again later.',
        
        # Business logic errors (80xx)
        BUSINESS['RESOURCE_CONFLICT']: 'A resource with this identifier already exists.',
        BUSINESS['OPERATION_NOT_ALLOWED']: 'This operation is not allowed in the current context.',
        BUSINESS['QUOTA_EXCEEDED']: 'You have exceeded your quota for this resource.',
        BUSINESS['INVALID_STATE']: 'The operation cannot be performed in the current state.',
        BUSINESS['BUSINESS_RULE_VIOLATION']: 'This action violates a business rule.'
    }
    
    return error_messages.get(error_code, 'An unknown error occurred.')
