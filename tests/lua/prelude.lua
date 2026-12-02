-- Shared helpers for the scenario files (run by tests/test_scripts.py in a fresh Lua 5.1 each).
-- check(ok, msg) and readModFile(rel) come from Python.

-- Loads a shipped script the way the game does: one chunk, run once.
function loadScript(rel)
    local chunk, err = loadstring(readModFile(rel), "@" .. rel)
    assert(chunk, err)
    chunk()
end

function approx(a, b, eps)
    return type(a) == "number" and type(b) == "number" and math.abs(a - b) <= (eps or 1e-9)
end

-- The game's SpecializationUtil, recording the listeners each script registers.
registered = {}
SpecializationUtil = {
    hasSpecialization = function(wanted, specs)
        for _, spec in ipairs(specs) do
            if spec == wanted then return true end
        end
        return false
    end,
    registerEventListener = function(vehicleType, event, listener)
        vehicleType.events = vehicleType.events or {}
        table.insert(vehicleType.events, event)
        vehicleType.listener = listener
    end
}

-- Logging records every line.
logInfo, logWarning = {}, {}
Logging = {
    info = function(f, ...) table.insert(logInfo, string.format(f, ...)) end,
    warning = function(f, ...) table.insert(logWarning, string.format(f, ...)) end
}

function count(t)
    local n = 0
    for _ in pairs(t) do n = n + 1 end
    return n
end

function joined(list)
    local parts = {}
    for _, v in ipairs(list) do table.insert(parts, tostring(v)) end
    return table.concat(parts, ",")
end
