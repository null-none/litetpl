# LiteTpl

Lightweight Python template engine inspired by Smarty. No dependencies.

## Install

Copy `litetpl.py` into your project.

## Syntax

| Tag | Description |
|-----|-------------|
| `{$var}` | Output variable (HTML-escaped) |
| `{$var\|filter}` | Output with filter |
| `{if $cond}...{/if}` | Condition |
| `{elseif $cond}` | Else-if branch |
| `{else}` | Else branch |
| `{foreach $list as $item}...{/foreach}` | Loop |
| `{include file='name.html' key=$val}` | Include sub-template |
| `{* comment *}` | Template comment |

## Filters

`upper` · `lower` · `capitalize` · `title` · `length` · `safe` · `default`

## Usage

```python
from litetpl import LiteTpl

# From string
tpl = LiteTpl("{$name|upper}, you have {$count} messages.")
print(tpl.render({"name": "alice", "count": 3}))
# ALICE, you have 3 messages.

# From file
tpl = LiteTpl(template_dir="templates")
tpl.load_file("page.html")
print(tpl.render({"title": "Home", "items": ["one", "two"]}))

# Custom filter
tpl = LiteTpl("{$price|usd}")
tpl.register_filter("usd", lambda v: f"${float(v):.2f}")
print(tpl.render({"price": 9.5}))
# $9.50
```

## Template example

```html
<h1>{$title|title}</h1>

{if $user}
  <p>Hello, {$user.name}!</p>
{else}
  <p>Hello, guest!</p>
{/if}

<ul>
{foreach $items as $item}
  <li>{$item}</li>
{/foreach}
</ul>

{include file='footer.html' year=2025}
```

## Nested variables

```python
tpl = LiteTpl("{$user.name} — {$user.role}")
tpl.render({"user": {"name": "Bob", "role": "admin"}})
```

## Raw HTML (`safe` filter)

```python
tpl = LiteTpl("{$html|safe}")
tpl.render({"html": "<b>bold</b>"})
```
