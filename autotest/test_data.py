# 9 параметризованных негативных проверок по классам ошибок
from dataclasses import dataclass


@dataclass
class AuthNegativeCase:
    case_id: str
    error_class: str
    title: str
    email: str
    password: str
    expected_result: str


NEGATIVE_AUTH_CASES = [
    # 1. Пустой идентификатор
    AuthNegativeCase(
        case_id="TC-AUTH-02",
        error_class="Пустой идентификатор",
        title="Пустой Email и валидный пароль",
        email="",
        password="ValidPassword123!",
        expected_result="Отказ во входе, отображение ошибки обязательного поля",
    ),
    # 2. Неверный формат
    AuthNegativeCase(
        case_id="TC-AUTH-03",
        error_class="Неверный формат",
        title="Email без символа @ (student.example.ru)",
        email="student.example.ru",
        password="ValidPassword123!",
        expected_result="Отказ во входе, ошибка формата email",
    ),
    AuthNegativeCase(
        case_id="TC-AUTH-04",
        error_class="Неверный формат",
        title="Email без доменной зоны (student@domain)",
        email="student@domain",
        password="ValidPassword123!",
        expected_result="Отказ во входе, ошибка формата email",
    ),
    AuthNegativeCase(
        case_id="TC-AUTH-05",
        error_class="Неверный формат",
        title="Email с пробелом внутри (stud ent@mail.ru)",
        email="stud ent@mail.ru",
        password="ValidPassword123!",
        expected_result="Отказ во входе, ошибка формата email",
    ),
    AuthNegativeCase(
        case_id="TC-AUTH-09",
        error_class="Неверный формат",
        title="SQL-инъекция в поле Email (' OR '1'='1)",
        email="' OR '1'='1",
        password="ValidPassword123!",
        expected_result="Отказ во входе, отклонение некорректной строки",
    ),
    AuthNegativeCase(
        case_id="TC-AUTH-10",
        error_class="Неверный формат",
        title="XSS-тег в поле Email (<script>alert(1)</script>)",
        email="<script>alert(1)</script>",
        password="ValidPassword123!",
        expected_result="Отказ во входе, экранирование/ошибка формата",
    ),
    # 3. Пустой пароль
    AuthNegativeCase(
        case_id="TC-AUTH-06",
        error_class="Пустой пароль",
        title="Валидный Email и пустой пароль",
        email="student_qa_test@mail.ru",
        password="",
        expected_result="Отказ во входе, требование ввести пароль",
    ),
    # 4. Неверный пароль
    AuthNegativeCase(
        case_id="TC-AUTH-07",
        error_class="Неверный пароль",
        title="Существующий Email и неверный пароль",
        email="student_qa_test@mail.ru",
        password="WrongPassword999!",
        expected_result="Отказ во входе, ошибка неверного логина или пароля",
    ),
    # 5. Несуществующий аккаунт
    AuthNegativeCase(
        case_id="TC-AUTH-08",
        error_class="Несуществующий аккаунт",
        title="Незарегистрированный Email",
        email="non_existent_qa_user_998877@mail.ru",
        password="ValidPassword123!",
        expected_result="Отказ во входе, аккаунт не найден",
    ),
]