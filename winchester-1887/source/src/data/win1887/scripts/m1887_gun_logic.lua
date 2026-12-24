-- Lever action, shells loaded one at a time. Times in script_param are seconds and match the animation file.
-- param.twin: the akimbo pair, which counts all its shells in the magazine and has no separate chamber.
local M = {}

function M.shoot(api)
    api:shootOnce(api:isShootingNeedConsumeAmmo())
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

function M.start_reload(api)
    local need = api:getNeededAmmoAmount()
    if (not api:getScriptParams().twin and not api:hasAmmoInBarrel()) then
        need = need + 1
    end
    api:cacheScriptData({ need = need, loaded = 0, finish_at = -1 })
    return true
end

local function loadOne(api)
    if (api:isReloadingNeedConsumeAmmo() and api:consumeAmmoFromPlayer(1) < 1) then
        return false
    end
    if (api:getScriptParams().twin or api:hasAmmoInBarrel()) then
        api:putAmmoInMagazine(1)
    else
        api:setAmmoInBarrel(true) -- the first spin of an empty gun chambers its shell
    end
    return true
end

function M.tick_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil) then
        return NOT_RELOADING, -1
    end
    local param = api:getScriptParams()
    local intro, loop, feed, ending = param.intro * 1000, param.loop * 1000, param.loop_feed * 1000, param.ending * 1000
    local time = api:getReloadTime()

    while (cache.loaded < cache.need and time >= intro + cache.loaded * loop + feed
        and (cache.finish_at < 0 or intro + (cache.loaded + 1) * loop <= cache.finish_at + 1)) do
        if (not loadOne(api)) then
            cache.need = cache.loaded
            break
        end
        cache.loaded = cache.loaded + 1
        if (not api:hasAmmoToConsume()) then
            cache.need = cache.loaded
        end
    end
    if (cache.finish_at < 0 and cache.loaded >= cache.need) then
        cache.finish_at = intro + cache.loaded * loop -- let the last spin land
    end
    api:cacheScriptData(cache)

    if (cache.finish_at < 0) then
        return TACTICAL_RELOAD_FEEDING, math.max(1, intro + cache.need * loop - time)
    elseif (time < cache.finish_at) then
        return TACTICAL_RELOAD_FEEDING, cache.finish_at - time
    elseif (time < cache.finish_at + ending) then
        return TACTICAL_RELOAD_FINISHING, cache.finish_at + ending - time
    end
    return NOT_RELOADING, -1
end

-- Cancelled: finish the spin that has started, shell included, then stop.
function M.interrupt_reload(api)
    local cache = api:getCachedScriptData()
    if (cache == nil or cache.finish_at >= 0) then
        return
    end
    local param = api:getScriptParams()
    local intro, loop = param.intro * 1000, param.loop * 1000
    local started = math.max(0, math.ceil((api:getReloadTime() - intro) / loop))
    cache.finish_at = intro + math.min(started, cache.need) * loop
    api:cacheScriptData(cache)
end

return M
