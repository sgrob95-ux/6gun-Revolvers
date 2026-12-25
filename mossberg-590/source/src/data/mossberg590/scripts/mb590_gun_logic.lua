-- Mossberg 590 with mixed shells: every shell is a live one or a blank, and nobody can tell which.
-- The dice are rolled on the server at the moment the hammer falls. Nothing about the next shell is stored on the gun
-- or sent to a client, so there is nothing to look up, and unloading or reloading cannot be used to sort shells.
-- Times in script_param are seconds and match the animation file.
local M = {}

function M.shoot(api)
    api:shootOnce(api:isShootingNeedConsumeAmmo())
end

-- shootOnce asks once per shot how many pellets fly. A blank goes through the whole shot (bang, flash, recoil, shell used)
-- with no pellets at all.
function M.modify_property(api, id, value)
    if (id == "bullet_amount" and math.random() < api:getScriptParams().blank_chance) then
        return 0
    end
    return value
end

function M.start_bolt(api)
    return true
end

function M.tick_bolt(api)
    local param = api:getScriptParams()
    local time = api:getBoltTime()
    if (time < param.bolt_feed * 1000) then
        return true
    end
    if (not api:hasAmmoInBarrel() and api:removeAmmoFromMagazine(1) ~= 0) then
        api:setAmmoInBarrel(true)
    end
    return time < param.bolt * 1000
end

-- Reload: with an empty chamber the action is racked open and one shell goes in through the ejection port (intro_empty).
-- After that one loop per shell fills the tube, and an ending brings the gun back up.
function M.start_reload(api)
    local param = api:getScriptParams()
    local empty = not api:hasAmmoInBarrel()
    api:cacheScriptData({
        chamber = empty,
        need = api:getNeededAmmoAmount(),
        loaded = 0,
        intro = (empty and param.intro_empty or param.intro) * 1000,
        loop = param.loop * 1000,
        finish_at = -1
    })
    return true
end

local function takeShell(api)
    return not api:isReloadingNeedConsumeAmmo() or api:consumeAmmoFromPlayer(1) == 1
end

function M.tick_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil) then
        return NOT_RELOADING, -1
    end
    local param = api:getScriptParams()
    local time = api:getReloadTime()

    if (cache.chamber and time >= param.intro_empty_feed * 1000) then
        cache.chamber = false
        if (takeShell(api)) then
            api:setAmmoInBarrel(true)
        end
        if (not api:hasAmmoToConsume()) then
            cache.need = 0
        end
    end
    while (not cache.chamber and cache.loaded < cache.need) do
        local start = cache.intro + cache.loaded * cache.loop
        if (time < start + param.loop_feed * 1000 or (cache.finish_at >= 0 and start + cache.loop > cache.finish_at + 1)) then
            break
        end
        if (not takeShell(api)) then
            cache.need = cache.loaded
            break
        end
        api:putAmmoInMagazine(1)
        cache.loaded = cache.loaded + 1
        if (not api:hasAmmoToConsume()) then
            cache.need = cache.loaded
        end
    end
    if (cache.finish_at < 0 and not cache.chamber and cache.loaded >= cache.need) then
        cache.finish_at = cache.intro + cache.loaded * cache.loop
    end
    api:cacheScriptData(cache)

    local ending = param.ending * 1000
    if (cache.finish_at < 0) then
        return TACTICAL_RELOAD_FEEDING, math.max(1, cache.intro + cache.need * cache.loop - time)
    elseif (time < cache.finish_at) then
        return TACTICAL_RELOAD_FEEDING, cache.finish_at - time
    elseif (time < cache.finish_at + ending) then
        return TACTICAL_RELOAD_FINISHING, cache.finish_at + ending - time
    end
    return NOT_RELOADING, -1
end

-- Cancelled: the step that has started is finished, so the action is never left open and a shell in hand still goes in.
function M.interrupt_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil or cache.finish_at >= 0) then
        return
    end
    local steps = math.max(0, math.ceil((api:getReloadTime() - cache.intro) / cache.loop))
    cache.finish_at = cache.intro + math.min(steps, cache.need) * cache.loop
    api:cacheScriptData(cache)
end

return M
