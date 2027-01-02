"""Bagimliliksiz JSON Schema (2020-12 alt kumesi) dogrulayicisi."""
import re
def _ok(v, n):
    if n == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if n == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if n == "boolean":
        return isinstance(v, bool)
    if n == "object":
        return isinstance(v, dict)
    if n == "array":
        return isinstance(v, list)
    if n == "string":
        return isinstance(v, str)
    if n == "null":
        return v is None
    return False
def validate(inst, schema, root=None, path="$"):
    root = root if root is not None else schema
    errs = []
    if schema is True or schema == {}:
        return errs
    if schema is False:
        return [path + ": sema her seyi reddediyor"]
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/"):
            return [path + ": desteklenmeyen $ref " + ref]
        t = root
        for part in ref[2:].split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            if not isinstance(t, dict) or part not in t:
                return [path + ": cozulemeyen $ref"]
            t = t[part]
        return validate(inst, t, root, path)
    ty = schema.get("type")
    if ty:
        names = ty if isinstance(ty, list) else [ty]
        if not any(_ok(inst, n) for n in names):
            return ["%s: tip %s bekleniyordu" % (path, ty)]
    if "enum" in schema and inst not in schema["enum"]:
        errs.append(path + ": enum disinda")
    if "const" in schema and inst != schema["const"]:
        errs.append(path + ": const uyusmuyor")
    if isinstance(inst, str):
        if "minLength" in schema and len(inst) < schema["minLength"]:
            errs.append(path + ": cok kisa")
        if "maxLength" in schema and len(inst) > schema["maxLength"]:
            errs.append(path + ": cok uzun")
        if "pattern" in schema and not re.search(schema["pattern"], inst):
            errs.append(path + ": pattern uyusmuyor")
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in schema and inst < schema["minimum"]:
            errs.append(path + ": minimum alti")
        if "maximum" in schema and inst > schema["maximum"]:
            errs.append(path + ": maksimum ustu")
    if isinstance(inst, list):
        if "minItems" in schema and len(inst) < schema["minItems"]:
            errs.append(path + ": az oge")
        if "maxItems" in schema and len(inst) > schema["maxItems"]:
            errs.append(path + ": cok oge")
        if schema.get("uniqueItems") and len(set(map(repr, inst))) != len(inst):
            errs.append(path + ": tekrarli oge")
        if "items" in schema:
            for i, x in enumerate(inst):
                errs += validate(x, schema["items"], root, "%s[%d]" % (path, i))
    if isinstance(inst, dict):
        for k in schema.get("required", []):
            if k not in inst:
                errs.append("%s.%s: zorunlu alan eksik" % (path, k))
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for k, v in inst.items():
            if k in props:
                errs += validate(v, props[k], root, path + "." + k)
            elif extra is False:
                errs.append("%s.%s: izin verilmeyen alan" % (path, k))
            elif isinstance(extra, dict):
                errs += validate(v, extra, root, path + "." + k)
    for key in ("allOf", "anyOf", "oneOf"):
        if key not in schema:
            continue
        branches = [validate(inst, s, root, path) for s in schema[key]]
        ok = sum(1 for b in branches if not b)
        if key == "allOf" and ok != len(branches):
            errs.append(path + ": allOf saglanmadi")
        if key == "anyOf" and ok == 0:
            errs.append(path + ": anyOf saglanmadi")
        if key == "oneOf" and ok != 1:
            errs.append(path + ": oneOf tam bir dal ister")
    return errs
