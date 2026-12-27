-- MG3. The mod sends mg3_bipod_down / mg3_bipod_up / mg3_rest (on the tripod) every tick; that pose sits above the idle pose.
-- When the gun has overheated the barrel is changed, which takes both hands, so it runs on the main track.
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local BIPOD_TRACK = default.SAFETY_TRACK
local MAIN_TRACK = default.MAIN_TRACK

local gun_kick_state = { shot = "shoot" }
local bipod = { up = {}, down = {}, rest = {} }

function bipod.up.entry(this, context) gun_kick_state.shot = "shoot" end
function bipod.down.entry(this, context) gun_kick_state.shot = "shoot_bipod" end
function bipod.rest.entry(this, context) gun_kick_state.shot = "shoot_bipod" end

local poses = {
    mg3_bipod_up = { state = bipod.up, animation = "static_idle", blend = 0.3 },
    mg3_bipod_down = { state = bipod.down, animation = "static_bipod", blend = 0.35 },
    mg3_rest = { state = bipod.rest, animation = "static_tripod", blend = 0.35 }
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
        context:runAnimation(gun_kick_state.shot, context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
    end
    return nil
end

local over_heat = setmetatable({}, { __index = default.over_heat_states.over_heat })

function over_heat.entry(this, context)
    context:runAnimation("barrel_change", context:getTrack(STATIC_TRACK_LINE, MAIN_TRACK), false, PLAY_ONCE_STOP, 0.12)
end

function over_heat.transition(this, context, input)
    if (input == this.INPUT_COOLING_HEAT) then
        return this.over_heat_states.normal
    end
end

-- both hands are at the barrel
local idle = setmetatable({}, { __index = default.main_track_states.idle })

function idle.transition(this, context, input)
    if (input == INPUT_INSPECT and context:isOverHeat()) then
        return nil
    end
    return default.main_track_states.idle.transition(this, context, input)
end

local M = setmetatable({
    gun_kick_state = gun_kick_state,
    over_heat_states = setmetatable({ over_heat = over_heat }, { __index = default.over_heat_states }),
    main_track_states = setmetatable({ idle = idle }, { __index = default.main_track_states })
}, { __index = default })

function M:initialize(context)
    default.initialize(self, context)
    gun_kick_state.shot = "shoot"
end

function M:states()
    local states = default.states(self)
    states[#states + 1] = bipod.up
    return states
end

return M
