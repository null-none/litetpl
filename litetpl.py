import re
import html
import os


class LiteTpl:

    def __init__(self, template_str=None, template_dir='.'):
        self.template_dir = template_dir
        self.template = template_str if template_str else ""
        self.filters = {
            'upper': str.upper,
            'lower': str.lower,
            'capitalize': str.capitalize,
            'title': str.title,
            'length': len,
            'safe': lambda x: x,
            'default': lambda val, default: val if val else default
        }
        self._compiled_code = None

    def load_file(self, filename):
        path = os.path.join(self.template_dir, filename)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Template not found: {path}")
        with open(path, 'r', encoding='utf-8') as f:
            self.template = f.read()
        return self

    def register_filter(self, name, func):
        self.filters[name] = func

    def _parse_params(self, tag_content):
        pattern = r'(\w+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|(\$[\w\.]+)|(\d+|true|false))'
        matches = re.findall(pattern, tag_content)
        params = {}
        for key, v_dq, v_sq, v_var, v_raw in matches:
            if v_var:
                params[key] = f"resolve(context, '{v_var.lstrip('$')}')"
            elif v_raw:
                val = v_raw.lower().replace('true', 'True').replace('false', 'False')
                params[key] = val
            else:
                params[key] = f"'{v_dq or v_sq}'"
        return params

    def _compile(self):
        code = [
            "def render_func(context, filters, resolve, include_func):",
            "    res = []",
            "    def echo(v): res.append(str(v))"
        ]
        indent = 1
        tokens = re.split(r'(\{.*?\})', self.template, flags=re.DOTALL)

        for token in tokens:
            if not token:
                continue

            if token.startswith('{') and token.endswith('}'):
                content = token[1:-1].strip()

                if content.startswith('*'):
                    continue

                if content.startswith('include '):
                    params = self._parse_params(content)
                    if 'file' in params:
                        f_name = params.pop('file')
                        p_str = ", ".join([f"'{k}': {v}" for k, v in params.items()])
                        code.append(f"{'    '*indent}echo(include_func({f_name}, {{{p_str}}}))")

                elif content.startswith('if '):
                    expr = self._parse_expr(content[3:])
                    code.append(f"{'    '*indent}if {expr}:")
                    indent += 1
                elif content.startswith('elseif '):
                    indent -= 1
                    expr = self._parse_expr(content[7:])
                    code.append(f"{'    '*indent}elif {expr}:")
                    indent += 1
                elif content == 'else':
                    indent -= 1
                    code.append(f"{'    '*indent}else:")
                    indent += 1
                elif content == '/if':
                    indent -= 1

                elif content.startswith('foreach '):
                    m = re.search(r'foreach\s+(\$[\w\.]+)\s+as\s+\$(\w+)', content)
                    if m:
                        src, item = m.groups()
                        code.append(f"{'    '*indent}for {item} in {self._resolve_str(src)}:")
                        indent += 1
                        code.append(f"{'    '*indent}context['{item}'] = {item}")
                elif content == '/foreach':
                    indent -= 1

                elif content.startswith('$'):
                    expr = self._parse_expr(content)
                    if '|safe' not in content:
                        expr = f"html.escape(str({expr}))"
                    code.append(f"{'    '*indent}echo({expr})")

            else:
                safe_text = token.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
                code.append(f"{'    '*indent}echo(\"{safe_text}\")")

        code.append("    return ''.join(res)")
        self._compiled_code = "\n".join(code)

    def _resolve_str(self, var_str):
        return f"resolve(context, '{var_str.lstrip('$')}')"

    def _parse_expr(self, expr):
        parts = expr.split('|')
        base = re.sub(r'\$[\w\.]+', lambda m: self._resolve_str(m.group(0)), parts[0].strip())
        for fltr in parts[1:]:
            base = f"filters.get('{fltr.strip()}', lambda x: x)({base})"
        return base

    def render(self, context=None):
        if context is None:
            context = {}
        if not self._compiled_code:
            self._compile()

        def resolve(ctx, path):
            curr = ctx
            for part in path.split('.'):
                if isinstance(curr, dict):
                    curr = curr.get(part)
                else:
                    curr = getattr(curr, part, None)
                if curr is None:
                    return ""
            return curr

        def include_runner(fname, params):
            new_ctx = context.copy()
            new_ctx.update(params)
            tpl = LiteTpl(template_dir=self.template_dir)
            try:
                tpl.load_file(fname)
                tpl.filters = self.filters
                return tpl.render(new_ctx)
            except Exception as e:
                return f"[include error: {e}]"

        local_scope = {'html': html}
        try:
            exec(self._compiled_code, local_scope)
            return local_scope['render_func'](context, self.filters, resolve, include_runner)
        except Exception as e:
            return f"LiteTpl render error: {e}"
