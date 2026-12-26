-- The weapons under the barrel. The shotgun throws its shell out when the pump comes back, the launcher keeps its case until it is opened.
-- state_machine_param: eject_time = seconds from the shot to the flying shell, -1 for none
local default = require("tacz_default_state_machine")
local main_track_states = default.main_track_states

local idle = setmetatable({}, { __index = main_track_states.idle })
local shell = { eject_at = -1 }

function idle.update(this, context)
    if (shell.eject_at >= 0 and context:getCurrentTimestamp() >= shell.eject_at) then
        context:popShellFrom(0)
        shell.eject_at = -1
    end
end

function idle.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local time = context:getStateMachineParams().eject_time
        if (time >= 0) then
            shell.eject_at = context:getCurrentTimestamp() + time * 1000
        end
        return nil
    end
    return main_track_states.idle.transition(this, context, input)
end

local M = setmetatable({
    main_track_states = setmetatable({ idle = idle }, { __index = main_track_states })
}, { __index = default })

function M:initialize(context)
    default.initialize(self, context)
    shell.eject_at = -1
end

return M
