"""Free tier: 10 core CDP tools."""
from ..core.cdp_client import CDP, find_target, list_targets

def navigate(url: str, tab_id: str | None = None) -> str:
    c = CDP(find_target(tab_id=tab_id)); r = c.navigate(url); c.close()
    return f"Navigated to {url}: {r.get('result', r)}"

def eval_js(expression: str, url_substr: str | None = None, tab_id: str | None = None) -> str:
    c = CDP(find_target(url_substr, tab_id)); r = c.eval(expression); c.close()
    return str(r.get("value", r))

def click(selector: str, tab_id: str | None = None) -> str:
    js = f"document.querySelector('{selector}').click(); 'clicked {selector}'"
    return eval_js(js, tab_id=tab_id)

def fill(selector: str, value: str, tab_id: str | None = None) -> str:
    js = f"(function(){{var e=document.querySelector('{selector}');e.focus();e.value='{value}';e.dispatchEvent(new Event('input',{{bubbles:true}}));e.dispatchEvent(new Event('change',{{bubbles:true}}));return 'filled {selector}'}})()"
    return eval_js(js, tab_id=tab_id)

def snapshot(url_substr: str | None = None) -> str:
    return eval_js("document.body.innerText", url_substr=url_substr)

def tabs() -> str:
    return "\n".join(f"{t['id']}  {t.get('url','')}" for t in list_targets() if t.get("type") == "page")

def get_cookies(url_substr: str | None = None) -> str:
    import json
    c = CDP(find_target(url_substr)); r = c.cookies(); c.close()
    return json.dumps(r, indent=2)

def wait_for(selector: str, timeout: int = 10, tab_id: str | None = None) -> str:
    js = f"new Promise((res,rej)=>{{let t=setInterval(()=>{{let e=document.querySelector('{selector}');if(e){{clearInterval(t);res('found {selector}')}}}},500);setTimeout(()=>rej('timeout'),{timeout*1000})}})"
    return eval_js(js, tab_id=tab_id)

def scrape_dom(url_substr: str | None = None) -> str:
    return eval_js("document.documentElement.outerHTML.slice(0,50000)", url_substr=url_substr)

def screenshot(path: str = "cdp_shot.png") -> str:
    c = CDP(); p = c.screenshot(path); c.close()
    return f"Saved {p}"
