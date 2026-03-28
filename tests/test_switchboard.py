import pytest

from app.switchboard import Switchboard
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1

@pytest.mark.parametrize("raw_input, expected_count", [
    ('1, Ivan', 2),
    ('1, Ivan, +787777, 2, Liza, +7999999, 3, Petr, +76666666', 9),
    ('', 1)
])
def test_items_amount_errors(raw_input: str, expected_count: int) -> None:
    switchboard = Switchboard()
    with pytest.raises(ValueError) as excinfo:
        switchboard.register_call(raw_input)
    
    assert f"Получено {expected_count} полей вместо 6." in str(excinfo.value)

@pytest.mark.parametrize("caller_phone, receiver_phone, expected_cross_border", [
    ("+79991234567", "+78881234567", False),  
    ("+15551234567", "+44201234567", False),  
    ("+79991234567", "+15551234567", True),   
    ("+15551234567", "+79991234567", True),  
])
def test_is_cross_border(caller_phone, receiver_phone, expected_cross_border):
    switchboard = Switchboard()
    raw_call = f"1,Caller,{caller_phone},2,Receiver,{receiver_phone}"
    
    active_call = switchboard.register_call(raw_call)
    
    assert active_call.is_cross_border == expected_cross_border
    
    expected_count = 1 if expected_cross_border else 0
    assert switchboard.get_cross_border_calls_count() == expected_count
    
def test_convert_id_to_integer() -> None:
    switchboard = Switchboard()
    
    with pytest.raises(ValueError) as excinfo:
        switchboard.convert_id_to_integer("privet")
    
    assert "Не удалось преобразовать 'privet' в ID" in str(excinfo.value)
    
@pytest.mark.parametrize("phone, expected", [
    ("+12345", True),          
    ("+123456789012345678", True), 
    ("+1234", False),         
    ("+1234567890123456789", False), 
    ("123456", False),       
    ("+123a56", False),       
])
def test_is_phone_number(phone, expected):
    sw = Switchboard()
    assert sw.is_phone_number(phone) == expected
    
def test_is_foreign_number() -> None:
    switchboard = Switchboard()
    
    assert switchboard.is_foreign_number("+4457632") 
    assert not switchboard.is_foreign_number("+77777777") 

def test_create_new_user_invalid_phone_raises_error() -> None:
    switchboard = Switchboard()
    invalid_phone = "123" \
    
    with pytest.raises(ValueError) as excinfo:
        switchboard.create_new_user(id="1", name="Test", phone=invalid_phone)
    
    assert f"Ошибка при создании пользователя. Невалидный номер: {invalid_phone}" in str(excinfo.value)
    
def test_set_active_calls_count() -> None:
    switchboard = Switchboard()
    
    switchboard.set_active_calls_count(3)
    assert switchboard.get_active_calls_count() == 3
    
    switchboard.set_active_calls_count(5)
    assert switchboard.get_active_calls_count() == 8

def test_set_cross_border_calls_count() -> None:
    switchboard = Switchboard()
    
    switchboard.set_cross_border_calls_count(3)
    assert switchboard.get_cross_border_calls_count() == 3
    
    switchboard.set_cross_border_calls_count(5)
    assert switchboard.get_cross_border_calls_count() == 8