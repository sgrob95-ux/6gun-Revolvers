-- MG3: an overheated gun gets a new barrel instead of cooling down. While it is changed the gun is locked (over_heat_time),
-- and then the barrel is cold at once. Between bursts it cools the way TaCZ does it.
local M = {}

function M.tick_heat(api, heat_timestamp)
    local heat = api:getHeatAmount()
    local since = api:getCurrentTimestamp() - heat_timestamp
    if (api:isOverheatLocked()) then
        if (since >= api:getOverheatTime()) then
            api:setHeatAmount(0)
            api:setOverheatLocked(false)
        end
    elseif (heat > 0 and since >= api:getCoolingDelay()) then
        api:setHeatAmount(math.max(0, heat - api:calcHeatReduction(heat_timestamp)))
    end
end

return M
