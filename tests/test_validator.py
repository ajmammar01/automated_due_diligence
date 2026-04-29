from validator import is_valid

def test_is_valid_success():
    """Test that a normal query returns success"""
    # This simulates a good user input
    result = is_valid("What is the price of Bitcoin?")
    assert result['status'] == 'success'

def test_is_valid_empty():
    """Test that an empty query returns an error"""
    # This simulates a user hitting enter without typing
    result = is_valid("")
    assert result['status'] == 'error'
    assert "invalid input" in result['message']