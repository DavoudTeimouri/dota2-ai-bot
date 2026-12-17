local Defend = require( GetScriptDirectory()..'/FunLib/aba_defend')

local bot = GetBot()
if bot == nil then return end
local botName = bot:GetUnitName()

if bot:IsInvulnerable() or not bot:IsHero() or not string.find(botName, "hero", 1, true) or bot:IsIllusion() then
	return
end

function GetDesire() return Defend.GetDefendDesire(bot, LANE_TOP) end
function Think() Defend.DefendThink(bot, LANE_TOP) end
