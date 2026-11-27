# Источники и их применение

Для книг использованы доступные описания, оглавления и фрагменты издателей; для статей — опубликованные аннотации и доступные материалы. Полное прочтение всех изданий не заявляется. Конкретные вызовы библиотек сверялись с официальной документацией и испытаниями. Дата обращения: 27.11.2026.

## Книги

[1] Myers G. J., Sandler C., Badgett T. The Art of Software Testing. 3rd ed. Wiley, 2011. URL: https://onlinelibrary.wiley.com/doi/book/10.1002/9781119202486

Применение: Негативные проверки и проектирование тестовых случаев.

[2] Ammann P., Offutt J. Introduction to Software Testing. 2nd ed. Cambridge University Press, 2016. URL: https://www.albany.edu/faculty/offutt/softwaretest/

Применение: Критерии тестирования и проверка графа этапов.

[3] Okken B. Python Testing with pytest. 2nd ed. Pragmatic Bookshelf, 2022. URL: https://pragprog.com/titles/bopytest2/

Применение: Фикстуры, параметризация и изоляция сценариев.

[4] Fowler M. Python Concurrency with asyncio. Manning, 2022. URL: https://www.manning.com/books/python-concurrency-with-asyncio

Применение: Конкурентный ввод-вывод и проверка неблокирующего ожидания.

[5] Lubanovic B. FastAPI: Modern Python Web Development. O’Reilly, 2023. URL: https://www.oreilly.com/library/view/fastapi/9781098135492/

Применение: Разделение маршрутов, моделей и тестов API.

[6] Ramalho L. Fluent Python. 2nd ed. O’Reilly, 2022. URL: https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/

Применение: Модель объектов, типизация и корутины Python.

[7] Percival H., Gregory B. Architecture Patterns with Python. O’Reilly, 2020. URL: https://www.oreilly.com/library/view/architecture-patterns-with/9781492052197/

Применение: Разделение прикладной логики и доступа к данным.

[8] Percival H. Test-Driven Development with Python. 2nd ed. O’Reilly, 2017. URL: https://www.oreilly.com/library/view/test-driven-development-with/9781491958698/

Применение: Связь функциональных тестов веб-интерфейса и модульных проверок.

[9] Melé A. Django 5 By Example. 5th ed. Packt, 2024. URL: https://www.packtpub.com/en-US/product/django-5-by-example-9781805125457

Применение: Формы, представления и страницы Django.

[10] Kleppmann M. Designing Data-Intensive Applications. O’Reilly, 2017. URL: https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/

Применение: Транзакции, целостность и эволюция схемы данных.

## Периодические публикации

[11] Zhu H., Hall P. A. V., May J. H. Software Unit Test Coverage and Adequacy // ACM Computing Surveys. 1997. Vol. 29, no. 4. P. 366–427. URL: https://doi.org/10.1145/267580.267590

Применение: Покрытие является критерием выполнения, но не доказательством корректности.

[12] Anand S. et al. An orchestrated survey of methodologies for automated software test case generation // Journal of Systems and Software. 2013. URL: https://research.google/pubs/an-orchestrated-survey-of-methodologies-for-automated-software-test-case-generation/

Применение: Автоматическая генерация входов дополняет ручной выбор важных случаев.

[13] Utting M., Pretschner A., Legeard B. A taxonomy of model-based testing approaches // Software Testing, Verification and Reliability. 2012. URL: https://doi.org/10.1002/stvr.456

Применение: Состояния отзыва дают модель переходов для тестирования.

[14] McMinn P. Search-based software test data generation: a survey // Software Testing, Verification and Reliability. 2004. URL: https://doi.org/10.1002/stvr.294

Применение: Поисковая генерация рассмотрена как направление развития; в поставке не реализована.

[15] Segura S., Fraser G., Sánchez A. B., Ruiz-Cortés A. A Survey on Metamorphic Testing // IEEE Transactions on Software Engineering. 2016. URL: https://doi.org/10.1109/TSE.2016.2532875

Применение: Для конверсии можно проверять обратимость; для графа — неизменность результата при перестановке независимых узлов.

[16] Barr E. T., Harman M., McMinn P., Shahbaz M., Yoo S. The Oracle Problem in Software Testing: A Survey // IEEE Transactions on Software Engineering. 2015. Vol. 41, no. 5. URL: https://discovery.ucl.ac.uk/id/eprint/1471263/

Применение: Ожидаемые время и стоимость вычисляются заранее, отдельно от реализации.

[17] Jia Y., Harman M. An Analysis and Survey of the Development of Mutation Testing // IEEE Transactions on Software Engineering. 2011. Vol. 37, no. 5. URL: https://doi.org/10.1109/TSE.2010.62

Применение: Мутационный анализ помогает оценивать тесты; в этой работе его результаты не заявляются.

[18] Yoo S., Harman M. Regression testing minimization, selection and prioritization: a survey // Software Testing, Verification and Reliability. 2012. Vol. 22, no. 2. URL: https://doi.org/10.1002/stvr.430

Применение: После исправления пароля и заголовка повторяются целевые проверки и полный набор.

[19] Ehsan A., Abuhaliqa M. A. M. E., Catal C., Mishra D. RESTful API Testing Methodologies: Rationale, Challenges, and Solution Directions // Applied Sciences. 2022. Vol. 12, no. 9. Article 4369. URL: https://doi.org/10.3390/app12094369

Применение: Контрактный fuzzing не заменяет проверку бизнес-правил и авторизации.

[20] Rothermel G., Harrold M. J. Analyzing regression test selection techniques // IEEE Transactions on Software Engineering. 1996. Vol. 22, no. 8. P. 529–551. URL: https://ieeexplore.ieee.org/document/536955/

Применение: Регрессионный набор нужен для сохранения поведения при изменениях версии.

## Документация и учебные материалы

[21] FastAPI. Async и await, зависимости, обработка ошибок. https://fastapi.tiangolo.com/async/

[22] SQLAlchemy. Asyncio extension. https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html

[23] SQLModel. Модели таблиц и данных. https://sqlmodel.tiangolo.com/

[24] Pydantic. Validators. https://docs.pydantic.dev/latest/concepts/validators/

[25] PostgreSQL 17. Документация. https://www.postgresql.org/docs/17/

[26] Django 5.2. Документация. https://docs.djangoproject.com/en/5.2/

[27] Индивидуальное задание «Барболин.pdf»; лекции преподавателя по тест-дизайну, структуре теста, API и тестовому окружению; презентации «Структура проекта API» и «ТЗ на разработку API». Учебные материалы, переданные студентом.
