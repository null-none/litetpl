from litetpl import LiteTpl

tpl = LiteTpl("{$name|upper}, you have {$count} messages.")
print(tpl.render({"name": "alice", "count": 3}))

tpl = LiteTpl("""
{if $user}
  Hello, {$user.name}!
{else}
  Hello, guest!
{/if}
""")
print(tpl.render({"user": {"name": "Bob"}}))

tpl = LiteTpl("""
{foreach $items as $item}
- {$item}
{/foreach}
""")
print(tpl.render({"items": ["Python", "Go", "Rust"]}))

tpl = LiteTpl("{$price|usd}")
tpl.register_filter("usd", lambda v: f"${float(v):.2f}")
print(tpl.render({"price": 9.5}))

tpl = LiteTpl(template_dir="templates")
tpl.load_file("page.html")
print(tpl.render({
    "title": "home page",
    "user": {"name": "Alice"},
    "items": ["Apples", "Bananas", "Cherries"],
}))
