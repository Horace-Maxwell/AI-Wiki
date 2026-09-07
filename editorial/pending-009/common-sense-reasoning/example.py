from itertools import product

VARIABLES = ("on_tray", "tray_moves", "held_fixed", "cup_moves")

def worlds(evidence):
    if not isinstance(evidence, dict) or any(k not in VARIABLES for k in evidence):
        raise ValueError("evidence must map known variable names to booleans")
    if any(type(value) is not bool for value in evidence.values()):
        raise ValueError("use true/false facts; omit unknown values")
    result = []
    for values in product((False, True), repeat=len(VARIABLES)):
        world = dict(zip(VARIABLES, values))
        carried = world["on_tray"] and world["tray_moves"] and not world["held_fixed"]
        if world["cup_moves"] != carried:
            continue
        if all(world[key] == value for key, value in evidence.items()):
            result.append(world)
    return result

def infer(evidence, use_default=False, query="cup_moves"):
    if query not in VARIABLES:
        raise ValueError("unknown query")
    if type(use_default) is not bool:
        raise ValueError("use_default must be boolean")
    compatible = worlds(evidence)
    if not compatible:
        raise ValueError("facts contradict the declared toy model")
    values = {world[query] for world in compatible}
    if len(values) == 1:
        return {"status":"entailed", "value":next(iter(values)), "assumptions":{}}
    if use_default and "held_fixed" not in evidence:
        assumed = {"held_fixed":False}
        selected = worlds({**evidence, **assumed})
        selected_values = {world[query] for world in selected}
        if selected and len(selected_values) == 1:
            return {"status":"default", "value":next(iter(selected_values)), "assumptions":assumed}
    return {"status":"unknown", "value":None, "assumptions":{}}

if __name__ == "__main__":
    observed = {"on_tray":True, "tray_moves":True}
    print("facts only:", infer(observed))
    print("with default:", infer(observed, True))
    print("new evidence:", infer({**observed, "held_fixed":True}, True))
    print("explicitly free:", infer({**observed, "held_fixed":False}))
