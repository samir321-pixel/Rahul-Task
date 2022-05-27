import uuid
 
 
def is_valid_uuid(value):
    try:
        uuid.UUID(value)
 
        return True
    except ValueError:
        return False
 
 
# isValid = is_valid_uuid('5338d5e4-6f3e-45fe-8af5-e2d96213b3f0')
isValid = is_valid_uuid('jbkjb')
print(isValid)
