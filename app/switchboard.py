from __future__ import annotations

from dataclasses import dataclass

from app.users import User, LocalUser, ForeignUser

from re import compile, match

LOCAL_PHONE_PREFIX = "+7"
PHONE_PATTERN = compile(r'^\+\d{5,18}$')

ITEMS = (
    "caller_id",
    "caller_name",
    "caller_phone",
    "receiver_id",
    "receiver_name",
    "receiver_phone"
)

ITEMS_LENGTH = 6

@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._active_calls_count = 0
        self._cross_border_calls_count = 0

    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        call_data = [item.strip() for item in raw_call.split(',')]
        
        try:
            caller_id, caller_name, caller_phone, \
            receiver_id, receiver_name, receiver_phone = call_data
        except ValueError:
            raise ValueError(f'''
                             Получено {len(call_data)} полей вместо {ITEMS_LENGTH}.
                             Ожидались поля: '{ITEMS}'
                             ''')
        
        caller = self.create_new_user(id = caller_id, name = caller_name, phone = caller_phone)
        receiver = self.create_new_user(id = receiver_id, name = receiver_name, phone = receiver_phone)
        
        active_call = ActiveCall(caller, receiver)
        
        if active_call.is_cross_border:
            self.set_cross_border_calls_count(1)
        
        self.set_active_calls_count(1)
            
        self._active_calls.append(active_call)
        
        return active_call
    
    def create_new_user(self, **data) -> User:
        id = data['id'] 
        name = data['name']
        phone = data['phone']
        
        id = self.convert_id_to_integer(id)
        
        if not self.is_phone_number(phone):
            raise ValueError(f"Ошибка при создании пользователя. Невалидный номер: {phone}")
        
        if self.is_foreign_number(phone):
            return ForeignUser(id, name, phone)

        return LocalUser(id, name, phone)

        
    def get_active_calls_count(self) -> int:
        return self._active_calls_count

    def set_active_calls_count(self, n: int) -> None:
        self._active_calls_count += n
        
    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count
    
    def set_cross_border_calls_count(self, n: int) -> None:
        self._cross_border_calls_count += n
    
    @staticmethod
    def is_phone_number(phone: str) -> bool:
        return bool(match(PHONE_PATTERN, phone))
    
    @staticmethod
    def is_foreign_number(phone: str) -> bool:
        return not phone.startswith(LOCAL_PHONE_PREFIX)
    
    @staticmethod
    def convert_id_to_integer(id: str) -> int:
        try:
            return int(id)
        except ValueError:
            raise ValueError(f"Не удалось преобразовать '{id}' в ID")
        