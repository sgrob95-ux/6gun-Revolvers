-- The mod's code sends ssiar_charge when the charged shot starts and ssiar_cancel when it is called off.
local default = require("tacz_default_state_machine")
local main_track_states = default.main_track_states
local idle = setmetatable({}, { __index = main_track_states.idle })

local function main_track(context) return context:getTrack(default.STATIC_TRACK_LINE, default.MAIN_TRACK) end

function idle.transition(this, context, input)
    if (input == "ssiar_charge") then
        context:runAnimation("charge", main_track(context), false, PLAY_ONCE_STOP, 0.05)
        return this.main_track_states.idle
    end
    if (input == "ssiar_cancel") then
        context:stopAnimation(main_track(context))
        return this.main_track_states.idle
    end
    -- nothing is thrown out, so there is no shell to eject
    if (input == INPUT_SHOOT) then
        return nil
    end
    return main_track_states.idle.transition(this, context, input)
end

return setmetatable({
    main_track_states = setmetatable({ idle = idle }, { __index = main_track_states })
}, { __index = default })
