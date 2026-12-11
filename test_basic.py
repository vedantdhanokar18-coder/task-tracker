from app.auth import hash_password, verify_password, create_token

def test_password_hashing():
    hashed = hash_password("example-pass")
    assert hashed != "example-pass"
    assert verify_password("example-pass", hashed)
    assert not verify_password("wrong-pass", hashed)

def test_token_is_created():
    assert isinstance(create_token(123), str)
