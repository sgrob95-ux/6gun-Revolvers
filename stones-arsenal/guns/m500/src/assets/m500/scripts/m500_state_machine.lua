-- M500: one shell. The fired case stays in the breech until the block is opened, so it is only thrown out during the reload.
-- The mod sends m500_bipod_down / m500_bipod_up / m500_rest (on the tripod) every tick; the bipod pose sits above the idle pose.
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local BIPOD_TRACK = default.SAFETY_TRACK
local MAIN_TRACK = default.MAIN_TRACK
local main_track_states = default.main_track_states

local idle = setmetatable({}, { __index = main_track_states.idle })
local gun_kick_state = { shot = "shoot" }
local case = { spent = false }
local bipod = { up = {}, down = {}, rest = {} }

function bipod.up.entry(this, context) gun_kick_state.shot = "shoot" end
function bipod.down.entry(this, context) gun_kick_state.shot = "shoot_bipod" end
function bipod.rest.entry(this, context) gun_kick_state.shot = "shoot_bipod" end

local poses = {
    m500_bipod_up = { state = bipod.up, animation = "static_idle", blend = 0.3 },
    m500_bipod_down = { state = bipod.down, animation = "static_bipod", blend = 0.35 },
    m500_rest = { state = bipod.rest, animation = "static_tripod", blend = 0.35 }
}

local function change_pose(this, context, input)
    local pose = poses[input]
    if (pose and pose.state ~= this) then
        context:runAnimation(pose.animation, context:getTrack(STATIC_TRACK_LINE, BIPOD_TRACK), false, LOOP, pose.blend)
        return pose.state
    end
end

for _, state in pairs(bipod) do
    state.transition = function(this, context, input) return change_pose(state, context, input) end
end

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        case.spent = true
        context:runAnimation(gun_kick_state.shot, context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

function idle.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        return nil
    end
    if (input == INPUT_RELOAD) then
        context:runAnimation(case.spent and "reload_empty" or "reload_dry", context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.1)
        case.spent = false
        return this.main_track_states.idle
    end
    return main_track_states.idle.transition(this, context, input)
end

local M = setmetatable({
    gun_kick_state = gun_kick_state,
    main_track_states = setmetatable({ idle = idle }, { __index = main_track_states })
}, { __index = default })

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.shot = "shoot"
    case.spent = false
end

function M:states()
    local states = default.states(self)
    states[#states + 1] = bipod.up
    return states
end

return M
