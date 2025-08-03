# First Aid Chatbot Module

def create_first_aid_blueprint():
    """Create and return the first aid blueprint"""
    from .routes import first_aid_bp
    return first_aid_bp

# For backward compatibility
first_aid_bp = create_first_aid_blueprint()

__all__ = ['first_aid_bp', 'create_first_aid_blueprint']
