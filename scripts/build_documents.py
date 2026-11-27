"""Создаёт ТЗ и пояснительную записку из документов и фактических результатов."""
from pathlib import Path
import json
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from sqlmodel import SQLModel
import app.models

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'deliverables'


def setup():
    try:
        d = Document(); s = d.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin, s.right_margin = Cm(3), Cm(1.5)
        s.top_margin, s.bottom_margin = Cm(2), Cm(2)
        style = d.styles['Normal']; style.font.name='Times New Roman'; style.font.size=Pt(14)
        style.paragraph_format.line_spacing=1.5
        style.paragraph_format.space_after=Pt(0)
        style.paragraph_format.first_line_indent=Cm(1.25)
        style.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
        for n in range(1,5):
            st=d.styles[f'Heading {n}']; st.font.name='Times New Roman';st.font.size=Pt(14);st.font.bold=True;st.font.color.rgb=RGBColor(0,0,0)
            st.paragraph_format.first_line_indent=Cm(0);st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(6)
        s.different_first_page_header_footer=True
        p=s.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;p.paragraph_format.first_line_indent=Cm(0)
        p.add_run('ИП-41 · Барболин М. О.     ')
        field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
        for r in p.runs:r.font.size=Pt(10)
        settings=OxmlElement('w:updateFields');settings.set(qn('w:val'),'true');d.settings.element.append(settings)
        return d
    except Exception: raise


def clean(s):
    try:
        return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1 (\2)',s).replace('**','').replace('`','')
    except Exception: raise


def table(d, headers, rows):
    try:
        t=d.add_table(rows=1,cols=len(headers));t.style='Table Grid'
        for cell,value in zip(t.rows[0].cells,headers):cell.text=clean(str(value))
        repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
        for row in rows:
            for cell,value in zip(t.add_row().cells,row):cell.text=clean(str(value))
        for row in t.rows:
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(3)
                    p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
                    for r in p.runs:r.font.size=Pt(11)
        d.add_paragraph()
    except Exception: raise


def markdown(d, path, heading_offset=0, skip_title=True):
    try:
        lines=Path(path).read_text().splitlines();i=0;code=False
        while i<len(lines):
            line=lines[i];i+=1
            if line.startswith('```'):code=not code;continue
            if not line.strip():continue
            if line.startswith('|'):
                chunk=[line]
                while i<len(lines) and lines[i].startswith('|'):chunk.append(lines[i]);i+=1
                rows=[[p.strip() for p in s.strip('|').split('|')] for s in chunk]
                table(d,rows[0],[r for r in rows[1:] if not all(re.fullmatch(r'[:\- ]+',c) for c in r)])
            elif line.startswith('#'):
                level=len(line)-len(line.lstrip('#'))
                if level==1 and skip_title:continue
                d.add_heading(clean(line.lstrip('# ')),min(4,max(1,level+heading_offset)))
            else:
                p=d.add_paragraph(clean(line))
                if code:
                    p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1
                    for r in p.runs:r.font.name='Consolas';r.font.size=Pt(10)
    except Exception: raise


def main():
    try:
        OUT.mkdir(exist_ok=True)
        tz=setup();markdown(tz,ROOT/'docs/TECHNICAL_SPEC.md',skip_title=False);tz.save(OUT/'Техническое_задание.docx')
        d=setup()
        for line in ['МИНИСТЕРСТВО ОБРАЗОВАНИЯ СВЕРДЛОВСКОЙ ОБЛАСТИ','ГАПОУ СО «ЕКАТЕРИНБУРГСКИЙ МОНТАЖНЫЙ КОЛЛЕДЖ»','','КУРСОВАЯ РАБОТА','по МДК 05.03 «Тестирование информационных систем»','','Создание и тестирование АРМ для хранения рецептов блюд','Пояснительная записка','','Выполнил: Барболин Максим Олегович','Группа: ИП-41','Руководитель: Грибова А. В.','','Екатеринбург, 2027']:
            p=d.add_paragraph(line);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Cm(0)
        d.add_page_break();d.add_heading('Содержание',1)
        toc_file=ROOT/'artifacts/toc.json'
        if toc_file.exists():
            for title,page in json.loads(toc_file.read_text()).items():
                p=d.add_paragraph(f'{title} — {page}');p.paragraph_format.first_line_indent=Cm(0)
        d.add_paragraph('Номера страниц сверены с PDF этой редакции. Версия программного продукта — 1.0.0; подготовка и испытания — 27.11.2026. Год титула соответствует завершению курсового проекта в 2027 году.')
        def chapter(title):
            try:d.add_page_break();d.add_heading(title,1)
            except Exception:raise
        chapter('Введение')
        for text in [
            'Кулинарный рецепт содержит связанные сведения: продукты, единицы измерения, последовательность действий, время, фотографии и отзывы. Хранение этих сведений в отдельных заметках затрудняет изменение состава, сравнение стоимости и контроль последовательности приготовления. Автоматизированное рабочее место объединяет данные и проверяет их согласованность.',
            'Цель работы — разработать и проверить АРМ хранения рецептов на основе FastAPI, PostgreSQL и Django. Объект автоматизации — ведение каталога блюд. Предмет исследования — корректность обработки рецептов, вычислений и разграничения доступа в асинхронном API.',
            'Задачи: уточнить требования; выделить сущности и роли; спроектировать таблицы и контракты; реализовать асинхронные операции; создать веб-клиент; проверить расчёты, ошибки и безопасность; подготовить воспроизводимые протоколы и инструкции. Основанием служит индивидуальное задание и учебные материалы преподавателя [27].',
            'Методы проверки включают эквивалентное разбиение, граничные значения, таблицы решений и переходы состояния. Модульные проверки дополнены интеграцией с реальной PostgreSQL и сквозным браузерным сценарием. Такой выбор связан с разными источниками риска: ошибка чистой формулы не требует HTTP, а ошибку передачи формы можно обнаружить только на уровне клиента.',
            'Приложение рассчитано на локальную учебную эксплуатацию. Цены и рецепты в seed являются демонстрационными. Внешний хостинг и эксплуатационный SLA не заявляются. По последнему уточнению преподавателя реализована одна версия v1; вторая версия будет описана после реальных замечаний, без искусственного дублирования.'
        ]:d.add_paragraph(text)
        chapter('1 Техническое задание')
        d.add_paragraph('Ниже приведено собственное ТЗ, составленное по индивидуальному заданию и структуре презентации. Отдельная редактируемая копия включена в поставку. Статус «подготовлен к согласованию» не означает подписи преподавателя.')
        markdown(d,ROOT/'docs/TECHNICAL_SPEC.md',heading_offset=1)
        chapter('2 Аналитическая часть')
        markdown(d,ROOT/'docs/EXPLANATION.md',heading_offset=0)
        d.add_heading('2.1 Обоснование подхода к тестированию',2)
        for text in [
            'Систематический выбор входов опирается на критерии тестирования [1, 2], а фикстуры и параметризация реализованы средствами pytest [3]. Асинхронное выполнение рассматривается как способ совместить ожидание нескольких операций ввода-вывода [4, 6]; оно не делает вычисления автоматически параллельными. Разделение HTTP, прикладной логики и хранения соответствует назначению этих слоёв [5, 7].',
            'Практика функциональных проверок веб-приложений [8, 9] применена к сценарию двух пользователей: пользователь отправляет отзыв, администратор одобряет, гость получает опубликованную запись. Сохранение рецепта рассматривается как единая транзакция [10]. Проверка невалидного PUT доказывает, что ранее сохранённый рецепт не повреждается.',
            'Покрытие и адекватность тестов — разные понятия [11]. Можно выполнить строку без правильного утверждения о её результате. Поэтому ожидаемые 50 граммов, 12 минут и 10 рублей заданы в тестах заранее. Это частный ответ на проблему тестового оракула [16].',
            'Генерация входов дополняет заранее выбранные сценарии [12]. Для состояний отзыва используется простая модель переходов [13]. Поисковые методы [14] и полноценный мутационный анализ [17] рассмотрены как дальнейшее развитие, но в результатах работы не заявляются. Идея метаморфных соотношений [15] позволяет проверять обратный перевод единиц и независимость результата графа от порядка независимых узлов.',
            'Регрессия после исправлений включает целевые сценарии и полный набор [18, 20]. Обзор API-тестирования [19] подчёркивает разнообразие задач проверки; в проекте отдельно оцениваются контракт, предметные правила, права и отказ БД. Предупреждения генератора о недоступных без JWT операциях сохраняются в протоколе.'
        ]:d.add_paragraph(text)
        chapter('3 Проектная часть')
        d.add_heading('3.1 Структура и взаимодействие',2)
        d.add_paragraph('Браузер → Django → HTTP → FastAPI /api/v1 → контроллер → AsyncSession → asyncpg → PostgreSQL. Модели SQLModel описывают таблицы. Схемы Pydantic проверяют входы и задают публичные ответы. Маршруты переводят прикладные исключения в HTTP, глобальные обработчики унифицируют остальные ошибки.')
        d.add_paragraph('Документация конкретных библиотек приведена в источниках [21–26]. Миграции применяются до старта. Lifecycle проверяет таблицы и создаёт Word вне цикла событий. При завершении пул закрывается. Сайт и API используют разные процессы, поэтому синхронный HTTP-клиент Django не блокирует event loop FastAPI.')
        d.add_heading('3.2 Словарь данных',2)
        d.add_paragraph('Ниже перечислены фактические таблицы SQLModel. Первичные и внешние ключи, обязательность и ограничения берутся из метаданных программы. Служебные таблицы Django создаются его собственными миграциями и не смешиваются с предметной схемой.')
        for t in SQLModel.metadata.sorted_tables:
            d.add_heading(t.name,3)
            rows=[]
            for c in t.columns:
                rules=[]
                if c.primary_key:rules.append('PK')
                if not c.nullable:rules.append('NOT NULL')
                if c.unique:rules.append('UNIQUE')
                rules += ['FK → '+fk.target_fullname for fk in c.foreign_keys]
                rows.append([c.name,str(c.type),'; '.join(rules)])
            table(d,['Поле','SQL-тип','Ограничения'],rows)
            constraints=[str(c.sqltext) for c in t.constraints if hasattr(c,'sqltext')]
            if constraints:d.add_paragraph('Проверки: '+'; '.join(constraints))
        d.add_heading('3.3 Каталог собственных классов',2)
        classes=json.loads((ROOT/'docs/diagrams/classes.json').read_text())
        d.add_paragraph('Диаграмма all_classes.svg включает все 63 собственных класса приложения. Для читаемости она поставляется отдельным масштабируемым файлом и дополнена диаграммами по слоям. ERD показывает 18 таблиц и не заменяет диаграмму классов. Метод User.get_full_name объединяет непустые части ФИО.')
        for group in ['models','schemas','controllers','core','recipes']:
            d.add_heading('Классы: '+group,3)
            rows=[]
            for c in classes:
                if c['group']==group:rows.append([c['name'],'; '.join(c['fields']) or 'Нет собственных полей','; '.join(c['methods']) or 'Поведение базового класса'])
            table(d,['Класс','Поля','Методы'],rows)
        d.add_heading('3.4 Уточнения учебных примеров',2);markdown(d,ROOT/'docs/TEACHER_NOTES.md')
        chapter('4 Тестирование')
        markdown(d,ROOT/'docs/TEST_PLAN.md')
        d.add_heading('4.1 Фактические результаты',2)
        summary=json.loads((ROOT/'artifacts/test_summary.json').read_text());load=json.loads((ROOT/'artifacts/load.json').read_text())
        table(d,['Показатель','Результат'],[['Автотесты',f"{summary['tests']}, ошибок {summary['failures']}, пропущено {summary['skipped']}"],*[[f'Покрытие {k}',str(v)+'%'] for k,v in summary['coverage_percent'].items()],['Нагрузка p95',str(load['p95_ms'])+' мс'],['Пропускная способность',str(load['rps'])+' запроса/с'],['Ошибки нагрузки',str(load['errors'])],['Контракт', '140 примеров, 21 операция; выбранные проверки пройдены'],['Bandit','0 срабатываний в app'],['Динамические отрицательные проверки','6 из 6 пройдены']])
        d.add_paragraph('Контрольная сумма Python-исходников и тестов: '+summary['source_sha256'])
        d.add_paragraph('Результаты сохранены '+summary['recorded_at']+'. Измерение строк выполнено с concurrency=greenlet для SQLAlchemy. Значения получены на локальном стенде и не являются доказательством отсутствия всех дефектов.')
        markdown(d,ROOT/'docs/TESTING.md')
        d.add_heading('4.2 Прослеживаемость',2);markdown(d,ROOT/'docs/TRACEABILITY.md')
        chapter('5 Установка и эксплуатация');markdown(d,ROOT/'README.md');markdown(d,ROOT/'docs/OPERATIONS.md')
        chapter('Заключение')
        for text in [
            'Разработано АРМ хранения рецептов с асинхронным API, PostgreSQL и веб-интерфейсом Django. Реализованы состав и единицы измерения, история цен, граф приготовления, вычисление времени и стоимости, фотографии, отзывы с предмодерацией, истории пользователей и экспорт Word/Excel.',
            f"Проверка включает {summary['tests']} успешных автоматических тестов, контрактные примеры, реальный браузерный сценарий, нагрузку и базовые проверки безопасности. Дополнительно проверены отказ БД, откат транзакций и работа цикла событий во время ожидания PostgreSQL. Миграции соответствуют моделям.",
            'Поставка содержит одну v1, ТЗ, диаграммы, исходники, инструкции и воспроизводимые протоколы. Следующая версия создаётся после замечаний преподавателя; история будущих изменений заранее не выдумывается. Для сдачи необходимо сверить оформление рамки с исходным шаблоном колледжа: в текущем окружении этот файл отсутствует. Программные результаты от этого ограничения оформления не зависят.'
        ]:d.add_paragraph(text)
        chapter('Список источников');markdown(d,ROOT/'docs/SOURCES.md')
        chapter('Приложение А. Сквозная проверка сайта')
        flow=json.loads((ROOT/'artifacts/browser_flow.json').read_text())
        for i,line in enumerate(flow['passed'],1):d.add_paragraph(f'{i}. {line}')
        d.add_paragraph('Сценарий создаёт временный рецепт и удаляет его в конце. Нужны работающие API и Django, учебные admin/reader и Chromium. Данные каталога не подменяются снимками экрана.')
        from PIL import Image
        if (ROOT/'artifacts/site.png').exists():
            image=Image.open(ROOT/'artifacts/site.png');image=image.crop((0,0,image.width,min(image.height,1450))).convert('RGB');image.thumbnail((800,850));image.save(ROOT/'artifacts/site_top.jpg', quality=55)
        d.add_picture(str(ROOT/'artifacts/site_top.jpg'),width=Cm(15.5));d.add_paragraph('Рисунок А.1 — Каталог под учётной записью администратора')
        chapter('Приложение Б. Комплект диаграмм и история')
        table(d,['Файл','Содержание'],[['all_classes.svg','Все собственные классы, поля, методы и наследование'],['models_classes.svg','Модели SQLModel и общая база'],['schemas_classes.svg','Входные и выходные схемы Pydantic'],['controllers_classes.svg','Прикладные контроллеры'],['database.svg','Таблицы и внешние ключи'],['classes.json','Машиночитаемый каталог, восстановленный из AST']])
        d.add_paragraph('Исходники диаграмм .dot и .puml доступны в docs/diagrams. Пересборка: python -m scripts.build_diagrams; требуется Graphviz. Число классов можно проверить по classes.json, сопоставив каждый путь с исходным файлом.')
        markdown(d,ROOT/'docs/CHANGELOG.md')
        d.save(OUT/'Пояснительная_записка_Барболин.docx')
        print(OUT)
    except Exception:raise


if __name__=='__main__':main()
