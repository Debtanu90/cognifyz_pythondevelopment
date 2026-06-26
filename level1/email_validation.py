import re

def validate_email(email):
    if not isinstance(email, str):
        return False, "Input must be a string"
    
    email = email.strip()

    #chance presence of @
    if '@' not in email:
        return False, "Missing '@' symbol"
    
    #split into local and domain parts
    parts = email.split('@')
    if len(parts) != 2:
        return False, "Multiple '@' symbol found"
    
    local, domain = parts

    #Validate loocal part (before@)
    if not local:
        return False, "Local part is empty"
    if len(local) > 64:
        return False, "Local part exceeds 64 characters"
    domain_patterns = r'^[a-zA-Z0-9.\-]+$'
    if not re.match(domain_patterns, domain):
        return False, "Domain contains invalid characters"
    if domain.startswith('-') and domain.endswith('-'):
        return False, "Domain cannot start or end with a hyphen"
    if '..' in domain:
        return False, "Domain cannot have consecutive dots"
    if '.' not in domain:
        return False, "Domain must contain at least one dot "
    
    tld = domain.split('.')[-1]
    if len(tld) <2:
        return False, "TLD must be at least 2 characters"
    if not tld.isalpha():
        return False,"TLD must contain only letters"
    return True, "Valid email address"


a = input("Enter email:")
print(validate_email(a))

    