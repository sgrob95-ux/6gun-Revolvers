-- M202: the rockets in the tubes are shown as they are used up, and every shot nudges the box towards the tube that fires.
-- Rockets leave in the order of the bones rocket_1 .. rocket_8: the front one of each tube first, then the rear ones.
local default = require("tacz_default_state_machine")
local STATIC_TRACK_LINE = default.STATIC_TRACK_LINE
local GUN_KICK_TRACK_LINE = default.GUN_KICK_TRACK_LINE
local LOAD_TRACK = default.PARALLEL_TRACK_1
local main_track_states = default.main_track_states
local FULL = 8

local rockets = { shown = -1, left = 0, shot_at = -10000, reload_at = -1 }
local gun_kick_state = {}
local loaded = {}
local idle = setmetatable({}, { __index = main_track_states.idle })

-- What is in the tubes right now. The server's count arrives a little late, so shots are counted here while firing.
local function count(context)
    local now = context:getCurrentTimestamp()
    local ammo = math.max(0, math.min(FULL, context:getAmmoCount()))
    if (rockets.reload_at >= 0) then
        if (now - rockets.reload_at > 300 and context:getReloadStateType() == 0) then
            rockets.reload_at = -1
        elseif (now - rockets.reload_at >= context:getStateMachineParams().swap_time * 1000) then
            return FULL
        end
    end
    if (now - rockets.shot_at > 600) then
        rockets.left = ammo
    else
        rockets.left = math.min(rockets.left, ammo)
    end
    return rockets.left
end

function loaded.update(this, context)
    local n = count(context)
    if (n ~= rockets.shown) then
        rockets.shown = n
        context:runAnimation("load_" .. n, context:getTrack(STATIC_TRACK_LINE, LOAD_TRACK), false, LOOP, 0)
    end
end

function gun_kick_state.transition(this, context, input)
    if (input == INPUT_SHOOT) then
        local left = math.max(1, count(context))
        context:runAnimation("shoot_" .. ((FULL - left) % 4 + 1), context:findIdleTrack(GUN_KICK_TRACK_LINE, false), true, PLAY_ONCE_STOP, 0)
        rockets.left = left - 1
        rockets.shot_at = context:getCurrentTimestamp()
    end
    return nil
end

function idle.transition(this, context, input)
    if (input == INPUT_RELOAD) then
        rockets.reload_at = context:getCurrentTimestamp()
    end
    return main_track_states.idle.transition(this, context, input)
end

local M = setmetatable({
    gun_kick_state = gun_kick_state,
    main_track_states = setmetatable({ idle = idle }, { __index = main_track_states })
}, { __index = default })

function M:initialize(context)
    default.initialize(self, context)
    rockets.shown = -1
    rockets.left = FULL
    rockets.shot_at = -10000
    rockets.reload_at = -1
end

function M:states()
    local states = default.states(self)
    states[#states + 1] = loaded
    return states
end

return M
