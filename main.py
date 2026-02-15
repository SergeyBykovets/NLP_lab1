import requests
from bs4 import BeautifulSoup
import csv
import re
from datetime import datetime


def clean_text(text):
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def parse_article(article, section_name):
    title = "Без заголовка"
    inner_span = article.find('span', class_='c-article-card__headline-inner')
    if inner_span:
        title = clean_text(inner_span.get_text(strip=True))
    else:
        headline_tag = article.find('a', class_=re.compile('headline'))
        if headline_tag:
            title = clean_text(headline_tag.get_text(strip=True))

    label_tag = article.find('span', class_='c-article-card__headline-label')
    label = clean_text(label_tag.get_text(strip=True)) if label_tag else None

    link = None
    headline_link = article.find('a', class_=re.compile('headline'))
    if headline_link:
        link = headline_link.get('href')
        if link and link.startswith('/'):
            link = 'https://suspilne.media' + link

    time_tag = article.find('time')
    time_text = clean_text(time_tag.get_text(strip=True)) if time_tag else "Дата не вказана"

    desc_tag = article.find('a', class_='c-article-card__desc')
    description = clean_text(desc_tag.get_text(strip=True)) if desc_tag else ""

    return {
        'section': section_name,
        'title': title,
        'label': label,
        'url': link,
        'time_text': time_text,
        'description': description[:200] + '...' if len(description) > 200 else description
    }


def parse_suspilne_section(url, section_name, limit=15):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

    print(f"\nЗавантаження: {section_name}")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return []
    except:
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    articles = soup.find_all('article', class_=re.compile('c-article-card'))

    news_list = []
    for article in articles[:limit]:
        news_list.append(parse_article(article, section_name))

    print(f"    {len(news_list)} новин")
    return news_list


def save_to_csv(data, filename):
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        writer.writerow(['Розділ', 'Заголовок', 'Мітка', 'Дата', 'Посилання', 'Опис'])

        for item in data:
            writer.writerow([
                item['section'],
                item['title'],
                item.get('label', ''),
                item['time_text'],
                item['url'],
                item['description']
            ])

    print(f"CSV: {filename}")

def main():
    print("ПАРСИНГ SUSPILNE.MEDIA")

    available_sections = [
        {'name': 'Головне', 'url': 'https://suspilne.media/'},
        {'name': 'Регіони', 'url': 'https://suspilne.media/top-regioniv/'},
        {'name': 'Війна', 'url': 'https://suspilne.media/war-ukraine-russia/'},
        {'name': 'Економіка', 'url': 'https://suspilne.media/economy/'},
        {'name': 'Культура', 'url': 'https://suspilne.media/culture/'},
        {'name': 'Політика', 'url': 'https://suspilne.media/politics/'}
    ]

    print("\nДоступні розділи:")
    for i, section in enumerate(available_sections, start=1):
        print(f"{i}. {section['name']}")

    while True:
        try:
            choices = input("\nВиберіть 3 розділи (через кому, наприклад 1,3,5): ")
            indices = [int(x.strip()) - 1 for x in choices.split(',')]

            if len(indices) != 3:
                raise ValueError

            selected_sections = [available_sections[i] for i in indices]
            break

        except (ValueError, IndexError):
            print("Неправильний ввід. Спробуйте ще раз.")

    print("\nОбрані розділи:")
    for s in selected_sections:
        print(f"• {s['name']}")

    all_news = []
    for section in selected_sections:
        news = parse_suspilne_section(section['url'], section['name'], limit=10)
        all_news.extend(news)

    if all_news:
        print(f"\nВсього: {len(all_news)} новин")

        stats = {}
        for news in all_news:
            stats[news['section']] = stats.get(news['section'], 0) + 1

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_to_csv(all_news, f"suspilne_news_{timestamp}.csv")

        print("\nГотово!")
    else:
        print("Новини не знайдені.")


if __name__ == "__main__":
    main()