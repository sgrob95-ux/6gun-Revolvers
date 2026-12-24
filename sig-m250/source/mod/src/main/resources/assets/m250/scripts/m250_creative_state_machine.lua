-- One M250. The mod sends m250_bipod_down / m250_bipod_up every tick; the bipod pose sits above the idle pose.
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local BIPOD_TRACK = default.SAFETY_TRACK
local MAIN_TRACK = default.MAIN_TRACK
local SHOT = "shoot_calm"

local bipod = { up = {}, down = {} }

function bipod.up.transition(this, context, input)
    if (input == "m250_bipod_down") then
        context:runAnimation("static_bipod", context:getTrack(STATIC_TRACK_LINE, BIPOD_TRACK), false, LOOP, 0.35)
        return bipod.down
    end
end

function bipod.down.transition(this, context, input)
    if (input == "m250_bipod_up") then
        context:runAnimation("static_idle", context:getTrack(STATIC_TRACK_LINE, BIPOD_TRACK), false, LOOP, 0.3)
        return bipod.up
    end
end

local gun_kick_state = {}

function bipod.up.entry(this, context) gun_kick_state.shot = SHOT end
function bipod.down.entry(this, context) gun_kick_state.shot = "shoot_calm" end

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        context:runAnimation(gun_kick_state.shot or SHOT, context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

-- the two oversized magazines are wider, so the hand has to reach further out
local idle = setmetatable({}, { __index = default.main_track_states.idle })
local RELOADS = { ["m250:mag_5000"] = "_5000", ["m250:mag_9999"] = "_9999" }

function idle.transition(this, context, input)
    if (input == INPUT_RELOAD) then
        local size = RELOADS[context:getAttachment("EXTENDED_MAG")] or ""
        local name = (context:getAmmoCount() <= 0) and "reload_empty" or "reload_tactical"
        context:runAnimation(name .. size, context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.2)
        return this.main_track_states.idle
    end
    return default.main_track_states.idle.transition(this, context, input)
end

local M = setmetatable({
    gun_kick_state = gun_kick_state,
    main_track_states = setmetatable({ idle = idle }, { __index = default.main_track_states })
}, { __index = default })

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.shot = SHOT
end

function M:states()
    local states = default.states(self)
    states[#states + 1] = bipod.up
    return states
end

return M
