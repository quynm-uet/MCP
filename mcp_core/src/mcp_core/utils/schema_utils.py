from typing import Any, Dict

from pydantic import BaseModel


def get_schema_without_refs(model_class: type[BaseModel]) -> Dict[str, Any]:
    schema = model_class.model_json_schema(mode="serialization")
    schema = _preserve_field_examples(schema, model_class)
    schema = _inline_refs(schema, schema.get("$defs", {}))
    if "$defs" in schema:
        del schema["$defs"]
    schema = _serialize_pydantic_objects(schema)
    return schema


def _preserve_field_examples(schema: Dict[str, Any], model_class: type[BaseModel]) -> Dict[str, Any]:
    if "properties" not in schema:
        return schema
    for field_name, field_info in model_class.model_fields.items():
        if field_name in schema["properties"]:
            if hasattr(field_info, "examples") and field_info.examples is not None:
                examples = []
                for example in field_info.examples:
                    if hasattr(example, 'model_dump'):
                        examples.append(example.model_dump(mode='json'))
                    else:
                        examples.append(example)
                schema["properties"][field_name]["examples"] = examples
    return schema


def _inline_refs(obj: Any, defs: Dict[str, Any]) -> Any:
    if isinstance(obj, dict):
        if "$ref" in obj:
            ref_path = obj["$ref"]
            if ref_path.startswith("#/$defs/"):
                def_name = ref_path.split("/")[-1]
                if def_name in defs:
                    inlined_def = _inline_refs(defs[def_name], defs)
                    result = inlined_def.copy() if isinstance(inlined_def, dict) else inlined_def
                    if isinstance(result, dict):
                        for key, value in obj.items():
                            if key != '$ref':
                                if key not in result or key in ['examples', 'title', 'description']:
                                    result[key] = value
                    return result
            return obj
        result = {}
        for key, value in obj.items():
            if key != "$defs":
                result[key] = _inline_refs(value, defs)
        return result
    elif isinstance(obj, list):
        return [_inline_refs(item, defs) for item in obj]
    else:
        return obj


def _serialize_pydantic_objects(obj: Any) -> Any:
    if hasattr(obj, 'model_dump'):
        return obj.model_dump(mode='json')
    elif isinstance(obj, dict):
        return {key: _serialize_pydantic_objects(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [_serialize_pydantic_objects(item) for item in obj]
    else:
        return obj
