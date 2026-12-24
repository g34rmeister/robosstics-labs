"""The code blocks of a lesson, read from the course's own repository. The tools here use them, so that lab and lesson stay the same."""
import html
import re
import urllib.request

SITE = 'https://raw.githubusercontent.com/g34rmeister/g34rmeister.github.io/main/'


def page(lesson):
    with urllib.request.urlopen(f'{SITE}robotics-{lesson}.html', timeout=60) as answer:
        return answer.read().decode('utf-8')


def blocks(lesson):
    found = re.findall(r'<pre class="article-code"[^>]*><code[^>]*>(.*?)</code></pre>', page(lesson), re.S)
    return [html.unescape(re.sub(r'<[^>]+>', '', block)).strip('\n') + '\n' for block in found]


def programs(lesson):
    """What the lesson starts with "ros2 run", in its code blocks and in the code in its text: {(package, program)}"""
    code = ' ; '.join(re.findall(r'<code[^>]*>(.*?)</code>', page(lesson), re.S))
    return set(re.findall(r'ros2 run (\w+) (\w+)', html.unescape(re.sub(r'<[^>]+>', '', code))))


def block_with(lesson, text):
    """The one code block of the lesson that contains this text."""
    found = [block for block in blocks(lesson) if text in block]
    if len(found) != 1:
        raise SystemExit(f'Lesson {lesson} has {len(found)} code blocks with "{text}", not one. Look at the lesson and at tools/.')
    return found[0]
