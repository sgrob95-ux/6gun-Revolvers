-- The mod's code sends ssiar_charge when the charged shot starts, ssiar_charge_silencer with the silencer, ssiar_charge_fast with the surge grip or ssiar_charge_fastest with both, ssiar_full when the orb has grown as far as it can,
-- ssiar_red when it is overcharged, ssiar_red_hold or ssiar_red_hold_grip once that has been shown, ssiar_white and ssiar_white_hold when it turns white, ssiar_launch, ssiar_launch_tap, ssiar_launch_red or ssiar_launch_white when the key is let go and ssiar_cancel when the shot is called off.
local default = require("tacz_default_state_machine")
local main_track_states = default.main_track_states
local idle = setmetatable({}, { __index = main_track_states.idle })
local charging = {}

local function main_track(context) return context:getTrack(default.STATIC_TRACK_LINE, default.MAIN_TRACK) end

function idle.transition(this, context, input)
    if (input == "ssiar_charge") then
        context:runAnimation("charge", main_track(context), false, PLAY_ONCE_HOLD, 0.05)
        return this.main_track_states.charging
    end
    if (input == "ssiar_charge_fast") then
        context:runAnimation("charge_fast", main_track(context), false, PLAY_ONCE_HOLD, 0.05)
        return this.main_track_states.charging
    end
    if (input == "ssiar_charge_silencer") then
        context:runAnimation("charge_silencer", main_track(context), false, PLAY_ONCE_HOLD, 0.05)
        return this.main_track_states.charging
    end
    if (input == "ssiar_charge_fastest") then
        context:runAnimation("charge_fastest", main_track(context), false, PLAY_ONCE_HOLD, 0.05)
        return this.main_track_states.charging
    end
    -- nothing is thrown out, so there is no shell to eject
    if (input == INPUT_SHOOT) then
        return nil
    end
    return main_track_states.idle.transition(this, context, input)
end

function charging.transition(this, context, input)
    if (input == "ssiar_full") then
        context:runAnimation("charge_full", main_track(context), false, LOOP, 0.1)
        return this.main_track_states.charging
    end
    if (input == "ssiar_launch") then
        context:runAnimation("launch", main_track(context), false, PLAY_ONCE_STOP, 0.03)
        return this.main_track_states.idle
    end
    if (input == "ssiar_launch_tap") then
        context:runAnimation("launch_tap", main_track(context), false, PLAY_ONCE_STOP, 0.02)
        return this.main_track_states.idle
    end
    if (input == "ssiar_red") then
        context:runAnimation("surge", main_track(context), false, PLAY_ONCE_HOLD, 0)
        return this.main_track_states.charging
    end
    if (input == "ssiar_red_hold") then
        context:runAnimation("charge_red", main_track(context), false, LOOP, 0)
        return this.main_track_states.charging
    end
    if (input == "ssiar_red_hold_grip") then
        context:runAnimation("charge_red_grip", main_track(context), false, LOOP, 0)
        return this.main_track_states.charging
    end
    if (input == "ssiar_launch_red") then
        context:runAnimation("launch_red", main_track(context), false, PLAY_ONCE_STOP, 0.03)
        return this.main_track_states.idle
    end
    if (input == "ssiar_white") then
        context:runAnimation("surge_white", main_track(context), false, PLAY_ONCE_HOLD, 0)
        return this.main_track_states.charging
    end
    if (input == "ssiar_white_hold") then
        context:runAnimation("charge_white", main_track(context), false, LOOP, 0)
        return this.main_track_states.charging
    end
    if (input == "ssiar_launch_white") then
        context:runAnimation("launch_white", main_track(context), false, PLAY_ONCE_STOP, 0.03)
        return this.main_track_states.idle
    end
    if (input == "ssiar_cancel") then
        context:stopAnimation(main_track(context))
        return this.main_track_states.idle
    end
    -- both hands are busy
    if (input == INPUT_SHOOT or input == INPUT_INSPECT) then
        return nil
    end
    return main_track_states.idle.transition(this, context, input)
end

return setmetatable({
    main_track_states = setmetatable({ idle = idle, charging = charging }, { __index = main_track_states })
}, { __index = default })
