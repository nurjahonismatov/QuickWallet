from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    first_name = State()
    last_name = State()
    email = State()
    date_of_birth = State()
    confirm = State()


class CardStates(StatesGroup):
    nickname = State()
    brand = State()
    last_four = State()
    set_default = State()


class TopUpStates(StatesGroup):
    custom_amount = State()
    confirm = State()


class AdminStates(StatesGroup):
    search_user = State()
    broadcast = State()
    block_reason = State()
