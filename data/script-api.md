# World Code scripting API

Signatures read from bloxd's type definitions, build `72s1ex.main.6adffc56.js`. Descriptions are not copied; press F8 in a custom world for bloxd's own docs.

## GameApi (261 members)

```ts
myId: string | null
thisPos: [number, number, number]
lobbyOwnerId: string | null
getPosition(entityId: EntityId): Pos
setPosition(entityId: EntityId, x: number | number[], y?: number, z?: number): void
getLifeformScale(lifeformId: LifeformId): number
setLifeformScale(lifeformId: LifeformId, scale: number): void
getPlayerIds(): PlayerId[]
playerIsInGame(playerId: PlayerId): boolean
playerIsLoggedIn(playerId: PlayerId): boolean
getPlayerPartyWhenJoined(playerId: PlayerId): { partyCode: string; playerDbIds: PlayerDbId[] } | null
getNumPlayers(): number
getBlockCoordinatesPlayerStandingOn(playerId: EntityId): number[][]
getBlockTypesPlayerStandingOn(playerId: EntityId): any[]
getUnitCoordinatesLifeformWithin(lifeformId: EntityId): number[][]
showShopTutorial(playerId: PlayerId): void
getShieldAmount(lifeformId: LifeformId): number
setShieldAmount(lifeformId: LifeformId, newShieldAmount: number): void
getHealth(lifeformId: LifeformId): number
applyHealthChange(lifeformId: LifeformId, changeAmount: number, whoDidDamage?: LifeformId | { lifeformId: LifeformId; withItem: string }, broadcastLifeformHurt?: boolean): boolean
setHealth(entityId: EntityId, newHealth: number | null, whoDidDamage?: LifeformId | { lifeformId: LifeformId; withItem: string }, increaseMaxHealthIfNeeded?: boolean): boolean
applyMeleeHit(hittingEId: LifeformId, hitEId: LifeformId, dirFacing: number[], bodyPartHit?: LifeformBodyPart | null, overrides?: { damage?: number | null; heldItemName?: string | null; horizontalKbMultiplier?: number; verticalKbMultiplier?: number; }): boolean
attemptApplyDamage({ eId, hitEId, attemptedDmgAmt, withItem, bodyPartHit, attackDir, showCritParticles, reduceVerticalKbVelocity, horizontalKbMultiplier, verticalKbMultiplier, broadcastEntityHurt, attackCooldownSettings, hittingSoundOverride, ignoreOtherEntitySettingCanAttack, isTrueDamage, damagerDbId, damageCause, }: PlayerAttemptDamageOtherPlayerOpts): boolean
createEnchantmentAttributesForItem(itemName: ItemName, enchantmentLevel: number): EnchantmentAttributes
forceRespawn(playerId: PlayerId, respawnPos?: number[]): void
killLifeform(lifeformId: LifeformId, whoKilled?: LifeformId | { lifeformId: LifeformId; withItem: string }): void
getCurrentKillstreak(playerId: PlayerId): number
clearKillstreak(playerId: PlayerId): void
isAlive(lifeformId: LifeformId): boolean
broadcastMessage(message: string | CustomTextStyling, style?: { fontWeight?: number | string; color?: string; colour?: string }): void
sendMessage(playerId: PlayerId, message: string | CustomTextStyling, style?: { fontWeight?: number | string; color?: string }): void
sendFlyingMiddleMessage(playerId: PlayerId, message: string | CustomTextStyling, distanceFromAction: number, lifetimeMs?: number): void
setClientOption<PassedOption extends ClientOption>(playerId: PlayerId, option: PassedOption, value: ClientOptions[PassedOption]): void
getClientOption<PassedOption extends ClientOption>(playerId: PlayerId, option: PassedOption): ClientOptions[PassedOption]
createShopItem(categoryKey: ShopCategoryKey, itemKey: ShopItemKey, item: ShopItem): void
updateShopItem(categoryKey: ShopCategoryKey, itemKey: ShopItemKey, changes: Partial<ShopItem>): void
deleteShopItem(categoryKey: ShopCategoryKey, itemKey: ShopItemKey): void
configureShopCategory(categoryKey: ShopCategoryKey, config: ShopCategoryConfig): void
createShopItemForPlayer(playerId: PlayerId, categoryKey: ShopCategoryKey, itemKey: ShopItemKey, item: ShopItem): void
updateShopItemForPlayer(playerId: PlayerId, categoryKey: ShopCategoryKey, itemKey: ShopItemKey, changes: Partial<ShopItem>): void
resetShopItemForPlayer(playerId: PlayerId, categoryKey: ShopCategoryKey, itemKey: ShopItemKey): void
configureShopCategoryForPlayer(playerId: PlayerId, categoryKey: ShopCategoryKey, config: ShopCategoryConfig): void
setClientOptions(playerId: PlayerId, optionsObj: Partial<ClientOptions>): void
setClientOptionToDefault(playerId: PlayerId, option: ClientOption): void
setTargetedPlayerSettingForEveryone<Setting extends OtherEntitySetting>(targetedPlayerId: EntityId, settingName: Setting, settingValue: OtherEntitySettings[Setting], includeNewJoiners?: boolean): void
setEveryoneSettingForPlayer<Setting extends OtherEntitySetting>(playerId: PlayerId, settingName: Setting, settingValue: OtherEntitySettings[Setting], includeNewJoiners?: boolean): void
setOtherEntitySetting<Setting extends OtherEntitySetting>(relevantPlayerId: PlayerId, targetedEntityId: EntityId, settingName: Setting, settingValue: OtherEntitySettings[Setting]): void
setOtherEntitySettings(relevantPlayerId: PlayerId, targetedEntityId: EntityId, settingsObject: Partial<OtherEntitySettings>): void
getOtherEntitySetting<Setting extends OtherEntitySetting>(relevantPlayerId: PlayerId, targetedEntityId: EntityId, settingName: Setting): OtherEntitySettings[Setting]
setOtherEntitySettingToDefault<Setting extends OtherEntitySetting>(relevantPlayerId: PlayerId, targetedEntityId: EntityId, settingName: Setting): void
playParticleEffect(opts: TempParticleSystemOpts | ParticlePresetOpts, clientPredictedBy?: EntityId | null): void
animateEntity(entityId: EntityId, animation: AnimationSchema | BlockbenchAnimationSchema | string | null, initialTimeFraction?: number, animationSpeed?: number): void
getEntityName(entityId: EntityId): string
getPlayerId(playerName: string): PlayerId | null
getPlayerDbId(playerId: PlayerId): PlayerDbId
getPlayerIdFromDbId(dbId: PlayerDbId): PlayerId | null
getMobDbId(mobId: MobId): MobDbId | null
kickPlayer(playerId: PlayerId, reason: string): void
isBlockInLoadedChunk(x: number, y: number, z: number): boolean
getBlock(x: number | number[], y?: number, z?: number): BlockName
getBlockId(x: number, y: number, z: number): BlockId
setBlock(x: number | number[], y: number | BlockName, z?: number, blockName?: BlockName): void
attemptWorldChangeBlock(initiatorDbId: PlayerDbId | null, x: number, y: number, z: number, blockName: BlockName, extraInfo?: WorldBlockChangedInfo | null): "preventChange" | "preventDrop" | void
getBlockSolidity(x: number | number[], y?: number, z?: number): boolean
setBlockRect(pos1: number[], pos2: number[], blockName: BlockName): void
setBlockWalls(pos1: number[], pos2: number[], blockName: BlockName, hasFloor?: boolean, hasCeiling?: boolean): void
copyChunk(fromPos: number[], toPos: number[]): void
getEmptyChunk(): GameChunk
getMetaInfo(blockName: BlockName | null | undefined): ItemMetaInfo
blockNameToBlockId(blockName: BlockName, allowInvalidBlock?: boolean): number | null
blockIdToBlockName(blockId: BlockId): BlockName
blockCoordToChunkId(pos: number[]): string
chunkIdToBotLeftCoord(chunkId: string): [number, number, number]
sendTopRightHelper(playerId: PlayerId, icon: string, text: string, opts: { duration?: number; width?: number; height?: number; color?: string; iconSizeMult?: number; textAndIconColor?: string; fontSize?: string; }): void
isMobile(playerId: PlayerId): boolean
getCurrencyAmount(playerId: PlayerId, currencyId: string): number | null
createItemDrop(x: number, y: number, z: number, itemName: ItemName, amount?: number | null, mergeItems?: boolean, attributes?: ItemAttributes, timeTillDespawn?: number, dropperId?: LifeformId | null, options?: ItemDropOptions): EntityId | null
setCantPickUpItem(playerId: PlayerId, itemId: EntityId): void
resetCanPickUpItem(playerId: PlayerId, itemId: EntityId): void
deleteItemDrop(itemId: EntityId): void
attemptCreateAudioEntity(x: number, y: number, z: number, soundName: string, volume?: number, options?: { refDistance?: number; maxHearDist?: number; rate?: number; }): EntityId | null
updateAudioEntity(eId: EntityId, opts: Partial<AudioEntityOpts>): void
deleteAudioEntity(eId: EntityId): void
getItemIDsOverlappingWithPlayer(playerId: PlayerId): EntityId[]
getInitialItemMetadata(itemName: string): Partial<BlockMetadataItem & NonBlockMetadataItem>
getItemStat<K extends keyof AnyMetadataItem>(lifeformId: LifeformId | null, itemName: ItemName, stat: K): AnyMetadataItem[K]
setItemStat<K extends CustomItemStat>(playerId: PlayerId, itemName: ItemName, stat: K, value: AnyMetadataItem[K]): void
setCameraDirection(playerId: PlayerId, direction: number[]): void
shakePlayerCamera(playerId: PlayerId, intensity: number, durationMs?: number): void
setPlayerOpacity(playerId: EntityId, opacity: number): void
setPlayerOpacityForOnePlayer(playerIdWhoViewsOpacityPlayer: PlayerId, playerIdOfOpacityPlayer: EntityId, opacity: number): void
now(): number
checkValid(entityId?: EntityId | null): boolean
setCanChangeBlock(playerId: PlayerId, x: number, y: number, z: number): void
setCantChangeBlock(playerId: PlayerId, x: number, y: number, z: number): void
resetCanChangeBlock(playerId: PlayerId, x: number, y: number, z: number): void
setCanChangeBlockType(playerId: PlayerId, blockName: BlockName): void
setCantChangeBlockType(playerId: PlayerId, blockName: BlockName): void
resetCanChangeBlockType(playerId: PlayerId, blockName: BlockName): void
setCanChangeBlockRect(playerId: PlayerId, pos1: number[], pos2: number[]): void
setCantChangeBlockRect(playerId: PlayerId, pos1: number[], pos2: number[]): void
resetCanChangeBlockRect(playerId: PlayerId, pos1: number[], pos2: number[]): void
setWalkThroughType(playerId: PlayerId, blockName: BlockName, disable?: boolean): void
setWalkThroughRect(playerId: PlayerId, pos1: number[], pos2: number[], updateType: WalkThroughType): void
giveItem(playerId: PlayerId, itemName: ItemName, itemAmount?: number | null, attributes?: ItemAttributes): number
inventoryIsFull(playerId: PlayerId): boolean
setItemSlot(playerId: PlayerId, itemSlotIndex: number, itemName: ItemName, itemAmount?: number | null, attributes?: ItemAttributes, tellClient?: boolean): void
removeItemName(playerId: PlayerId, itemName: ItemName, amount: number): void
getItemSlot(playerId: PlayerId, itemSlotIndex: number): InvenItem | null
findItem(playerId: PlayerId, itemName: ItemName): number | null
hasItem(playerId: PlayerId, itemName: ItemName): boolean
getInventoryItemAmount(playerId: PlayerId, itemName: ItemName): number
clearInventory(playerId: PlayerId): void
setSelectedInventorySlotI(playerId: PlayerId, newI: number): void
getSelectedInventorySlotI(playerId: PlayerId): number
getHeldItem(playerId: PlayerId): InvenItem | null
getInventoryFreeSlotCount(playerId: PlayerId): number
canOpenStandardChest(playerId: PlayerId, chestX: number, chestY: number, chestZ: number): boolean | null
openChestForPlayer(playerId: PlayerId, x: number, y: number, z: number): void
closeChestForPlayer(playerId: PlayerId): void
getCraftingRecipesForPlayer(playerId: PlayerId): Record<string, RecipesForItem>
giveStandardChestItem(chestPos: number[], itemName: ItemName, itemAmount?: number, playerId?: PlayerId, attributes?: ItemAttributes): number
removeItemNameFromStandardChest(chestPos: number[], itemName: ItemName, amount: number, playerId?: PlayerId): void
getStandardChestFreeSlotCount(chestPos: number[]): number | null
getStandardChestItemAmount(chestPos: number[], itemName: ItemName): number
getStandardChestItemSlot(chestPos: number[], idx: number): InvenItem | null
getStandardChestItems(chestPos: number[]): (InvenItem | null)[]
setStandardChestItemSlot(chestPos: number[], idx: number, itemName: ItemName, itemAmount?: number | null, playerId?: PlayerId, attributes?: ItemAttributes): void
findStandardChestItem(chestPos: number[], itemName: ItemName): number | null
getMoonstoneChestItemSlot(playerId: PlayerId, idx: number): InvenItem | null
getMoonstoneChestItems(playerId: PlayerId): (InvenItem | null)[]
setMoonstoneChestItemSlot(playerId: PlayerId, idx: number, itemName: ItemName, itemAmount?: number | null, metadata?: ItemAttributes): void
setBlockData(x: number, y: number, z: number, data: object): void
getBlockData(x: number, y: number, z: number): any
getLobbyName(): string
isPublicLobby(): boolean
getLobbyType(): LobbyType
progressBarUpdate(playerId: PlayerId, toFraction: number, toDuration?: number): void
initiateMiddleScreenBar(playerId: PlayerId, duration: number, chargeExpiresAutomatically?: boolean, horizontalBarRemOffset?: number): void
removeMiddleScreenBar(playerId: PlayerId): void
sendHitmarker(playerId: PlayerId, isCrit?: boolean, directionVector?: number[] | null): void
setDirectionArrow(playerId: PlayerId, id: string, position: number[], text?: string | CustomTextStyling | null, showDistance?: boolean, style?: TextStyle | null): void
clearDirectionArrow(playerId: PlayerId, id?: string | null): void
editItemCraftingRecipes(playerId: PlayerId, itemName: ItemName, recipesForItem: RecipesForItem): void
resetItemCraftingRecipes(playerId: PlayerId, itemName: string | null): void
removeItemCraftingRecipes(playerId: PlayerId, itemName: string | null): void
isInsideRect(coordsToCheck: number[], pos1: number[], pos2: number[], addOneToMax?: boolean): boolean
getEntitiesInRect(minCoords: number[], maxCoords: number[]): EntityId[]
getEntityType(entityId: EntityId): EntityType
getItemDropName(itemEId: EntityId): ItemName | null
deleteAllItems(): void
createMobHerd(): MobHerdId
attemptSpawnMob<TMobType extends MobType>(mobType: TMobType, x: number, y: number, z: number, opts?: MobSpawnOpts<TMobType>): MobId | null
despawnMob(mobId: MobId): void
getDefaultMobSetting<TMobType extends MobType, TMobSetting extends MobSetting>(mobType: TMobType, setting: TMobSetting): MobSettings<TMobType>[TMobSetting]
setDefaultMobSetting<TMobType extends MobType, TMobSetting extends MobSetting>(mobType: TMobType, setting: TMobSetting, value: MobSettings<TMobType>[TMobSetting]): void
getMobSetting<TMobSetting extends MobSetting>(mobId: MobId, setting: TMobSetting, returnDefaultIfNotOverridden?: boolean): MobSettings<MobType>[TMobSetting]
setMobSetting<TMobSetting extends MobSetting>(mobId: MobId, setting: TMobSetting, value: MobSettings<MobType>[TMobSetting]): void
getNumMobs(): number
getMobIds(): MobId[]
getMobAiState(mobId: MobId): { state: MobAiState; params: MobAiStateParams<MobAiState> }
setMobAiState<TState extends MobAiState>(mobId: MobId, state: TState, params: MobAiStateParams<TState>, opts?: MobAiStateOptions): void
passifyHostility(mobId: MobId, targetLifeformId: LifeformId): void
attemptCreateThrowable(throwerEId: EntityId, itemName: ThrowableItem, position: [number, number, number], direction: [number, number, number], velocityMult?: number, damageMult?: number, gravityMult?: number, attributes?: ItemAttributes): string
deleteThrowable(eId: EntityId): boolean
attemptCreateMeshEntity<MeshType extends MeshEntityType>(type: MeshType, opts: MeshEntityOpts[MeshType], name?: string, physicsOptions?: MeshEntityPhysicsOpts, initiatorId?: EntityId): EntityId | null
updateMeshEntity<MeshType extends MeshEntityType>(eId: EntityId, type: MeshType, opts: MeshEntityOpts[MeshType]): void
deleteEntity(eId: EntityId): boolean
deleteMeshEntity(eId: EntityId): boolean
applyImpulse(eId: EntityId, xImpulse: number, yImpulse: number, zImpulse: number): void
getVelocity(eId: EntityId): Pos
setVelocity(eId: EntityId, x: number, y: number, z: number): void
setEntityHeading(entityId: EntityId, newHeading: number): void
getEntityHeading(entityId: EntityId): number
getEntityRotation(entityId: EntityId): Pos
setEntityRotation(entityId: EntityId, xRotation: number, yRotation: number, zRotation: number): void
getItemAmount(itemId: EntityId): number
setItemAmount(itemId: EntityId, newAmount: number): void
setMaxPlayers(softMaxPlayers: number, maxPlayers: number): void
setJoinsWaitForAds(joinsWait: boolean): void
matchmakePlayer(playerId: PlayerId, game?: string, lobbyName?: string): void
addQTE<T extends QTEType>(playerId: PlayerId, qteParameters: QTEClientParameters<T>): QTERequestId
deleteQTE(playerId: PlayerId, id: QTERequestId): void
hasActiveQTE(playerId: PlayerId): boolean
deleteUiRequest(playerId: PlayerId, id: UiRequestId): void
sendOverShopInfo(playerId: PlayerId, info: string | CustomTextStyling): void
openShop(playerId: PlayerId, toggle?: boolean, forceCategoryKey?: ShopCategoryKey | null, onlyIfNonEmpty?: boolean): void
applyEffect(lifeformId: LifeformId, effectName: string, duration: number | null, customEffectInfo: { icon?: IngameIconName | ItemName; onEndCb?: () => void; displayName?: string | TranslatedText } & Partial<InbuiltEffectInfo>): void
hasEffect(lifeformId: LifeformId, name: string, atOrAboveLevel?: number): boolean
getEffectLevel(lifeformId: LifeformId, name: string): number
getEffects(lifeformId: LifeformId): string[]
removeEffect(lifeformId: LifeformId, name: string): void
changePlayerIntoSkin(playerId: PlayerId, cosmeticType: CosmeticType, cosmeticName: CosmeticName): void
removeAppliedSkin(playerId: PlayerId): void
getPlayerCosmetic(playerId: PlayerId, cosmeticType: CosmeticType): CosmeticName
scalePlayerMeshNodes(playerId: EntityId, nodeScales: EntityMeshScalingMap): void
updateEntityNodeMeshAttachment<MeshType extends MeshEntityType>(eId: EntityId, node: EntityNamedNode, type: MeshType | null, opts?: MeshEntityOpts[MeshType], offset?: Pos, rotation?: Pos): void
setPlayerPose(playerId: PlayerId, pose: PlayerPose, poseOffset?: Pos): void
setPlayerPhysicsState(playerId: PlayerId, physicsState: PlayerPhysicsState<PhysicsType>, positionOffset?: Pos): void
getPlayerPhysicsState(playerId: PlayerId): PlayerPhysicsState<PhysicsType>
setPlayerVehicle(playerId: PlayerId, vehicleEId: EntityId, seatIndex?: number): void
exitPlayerVehicle(playerId: PlayerId): void
getVehicleSeats(vehicleEId: EntityId): VehicleSeat[]
getVehicleSetting<TSetting extends SettableVehicleSetting>(vehicleEId: EntityId, setting: TSetting, returnDefaultIfNotOverridden?: boolean): SettableVehicleSettingValue<TSetting>
setVehicleSetting<TSetting extends SettableVehicleSetting>(vehicleEId: EntityId, setting: TSetting, value: SettableVehicleSettingValue<TSetting>): void
attemptSpawnVehicle(vehicleType: MeshEntityVehicleType, x: number, y: number, z: number, opts?: VehicleSpawnOpts): EntityId | null
despawnVehicle(vehicleId: EntityId): void
addFollowingEntityToPlayer(playerId: EntityId, eId: EntityId, offset?: number[], followsPlayerRotation?: boolean): void
removeFollowingEntityFromPlayer(playerId: EntityId, entityEId: EntityId): void
setCameraZoom(playerId: PlayerId, zoom: number): void
playSound(playerId: PlayerId, soundName: string, volume: number, rate: number, posSettings?: { playerIdOrPos: EntityId | number[]; maxHearDist?: number; refDistance?: number; }): void
broadcastSound(soundName: string, volume: number, rate: number, posSettings?: { playerIdOrPos: EntityId | number[]; maxHearDist?: number; refDistance?: number; }, exceptPlayerId?: PlayerId | null): void
playClientPredictedSound(soundName: string, volume: number, rate: number, posSettings?: { playerIdOrPos: EntityId | number[]; maxHearDist?: number; refDistance?: number; }, predictedBy?: EntityId): void
calcExplosionForce(eId: EntityId, explosionType: ExplosionType, knockbackFactor: number, explosionRadius: number, explosionPos: number[], ignoreProjectiles: boolean): { force: Pos; forceFrac: number; }
addCustomKillfeedMessage(killer: { eId: EntityId } | { name: string; colour: string }, victim: { eId: EntityId } | { name: string; colour: string }, withItem: string): void
getPlayerTargetInfo(playerId: PlayerId): { position: Pos; normal: Pos; adjacent: Pos }
getPlayerFacingInfo(playerId: PlayerId): { camPos: Pos; dir: Pos; angleDir: AngleDir; moveHeading: number }
raycastForBlock(fromPos: number[], dirVec: number[]): BlockRaycastResult
preventFallDamageNextGrounding(playerId: PlayerId): void
isPlayerCrouching(playerId: PlayerId): boolean
getAuraInfo(playerId: PlayerId): { level: number; totalAura: number; auraPerLevel: number }
setTotalAura(playerId: PlayerId, totalAura: number): void
setAuraLevel(playerId: PlayerId, level: number): void
applyAuraChange(playerId: PlayerId, auraDiff: number): number
updateMeshParticleSystems(updates: MeshParticleSystemUpdates): void
registerAnalyticsEvent(playerId: string, eventType: string, eventValue: string | null, gameCategoryId: string | null, gameStartTimeMs: number, position?: Pos | null, numericValue?: number | null): void
registerAnalyticsPlayerPosition(playerId: string, gameCategoryId: string | null, gameStartTimeMs: number, position?: Pos | null): void
getLobbyDbValue(key: string): string | number | null
setLobbyDbValue(key: string, value: string | number): void
deleteLobbyDbValue(key: string): void
deleteAllLobbyDbValues(): void
getPlayerDbValue(playerId: PlayerId, key: string): string | number | null
setPlayerDbValue(playerId: PlayerId, key: string, value: string | number): void
deletePlayerDbValue(playerId: PlayerId, key: string): void
deleteAllPlayerDbValues(playerId: PlayerId): void
setCurrency(playerId: PlayerId, currencyId: string, info: UgcCurrencyInfo): void
deleteCurrency(playerId: PlayerId, currencyId: string): void
setCurrencyAmount(playerId: PlayerId, currencyId: string, amount: number, subtext?: string | CustomTextStyling): void
giveCurrencyAmount(playerId: PlayerId, currencyId: string, amount: number): void
setChunkAsSchematic(schematicPath: string, srcCoords: Pos, destCoords: Pos): void
getSchematicDimensions(schematicPath: string): Pos
setCallbackValueFallback(cbName: UserCallbacks, value: any): void
setPlayerGamemode(playerId: PlayerId, gamemode: WorldGamemode): void
getPlayerGamemode(playerId: PlayerId): WorldGamemode
isNearInterrupt(): boolean
queueMiddleTextLower(playerId: PlayerId, text: string | CustomTextStyling, duration: number): QueuedCommandId
queueMiddleTextUpper(playerId: PlayerId, text: string | CustomTextStyling, duration: number): QueuedCommandId
queueCrosshairText(playerId: PlayerId, text: string | CustomTextStyling, duration: number): QueuedCommandId
getQueuedStatus(id: QueuedCommandId): QueuedStatusString
removeFromQueue(id: QueuedCommandId): void
addUiRequest(playerId: PlayerId, parameters: UiRequestClientParameters, timeoutAfterMs?: number): UiRequestId
addUiRequestPopup(playerId: PlayerId, requestText: string): UiRequestId | null
matchmakeToVariation(playerId: PlayerId, varname: string): void
getVariation(): string
isUsingCustomGameTexturePack(playerId: PlayerId): boolean
promptProductPurchase(playerId: PlayerId, productId: string): string | null
promptMembershipPurchase(playerId: PlayerId, membershipId: string): string | null
getPlayerMemberships(playerId: PlayerId): string[]
getProductInfo(productId: string): CreatorProductInfo | null
getMembershipInfo(membershipId: string): CreatorMembershipInfo | null
log(message: any): void
```

## Callbacks (87)

```ts
tick
onClose
onPlayerJoin
onPlayerLeave
onPlayerJump
onRespawnRequest
playerCommand
onPlayerChat
onPlayerAttemptChangeBlock
onPlayerChangeBlock
onBlockStand
onBlockStandStart
onBlockStandStop
onPlayerAttemptCraft
onPlayerCraft
onPlayerAttemptOpenChest
onPlayerOpenedChest
onPlayerMoveItemOutOfInventory
onPlayerDropItem
onPlayerPickedUpItem
onPlayerSelectInventorySlot
onPlayerAttack
onPlayerDamagingOtherPlayer
onPlayerDamagingMob
onMobDamagingPlayer
onMobDamagingOtherMob
onAttemptKillPlayer
onPlayerKilledOtherPlayer
onMobKilledPlayer
onPlayerKilledMob
onMobKilledOtherMob
onPlayerPotionEffect
onPlayerReceivingKnockback
onPlayerDamagingMeshEntity
onPlayerBreakMeshEntity
onPlayerUsedThrowable
onPlayerThrowableHitTerrain
onTouchscreenActionButton
onPlayerMoveInvenItem
onPlayerMoveItemIntoIdxs
onPlayerSwapInvenSlots
onPlayerMoveInvenItemWithAmt
onPlayerAttemptAltAction
onPlayerAltAction
onPlayerClick
onPlayerClickUp
onClientOptionUpdated
onMobSettingUpdated
onInventoryUpdated
onChestUpdated
onWorldAttemptChangeBlock
onWorldChangeBlock
onCreateBloxdMeshEntity
onEntityCollision
onPlayerAttemptSpawnMob
onWorldAttemptSpawnMob
onPlayerSpawnMob
onWorldSpawnMob
onWorldAttemptDespawnMob
onMobDespawned
onPlayerAttemptSpawnVehicle
onWorldAttemptSpawnVehicle
onPlayerSpawnVehicle
onWorldSpawnVehicle
onVehicleDespawned
onEntityDeleted
onChunkLoaded
onPlayerRequestChunk
onItemDropCreated
onPlayerStartChargingItem
onPlayerFinishChargingItem
onPlayerAttemptFish
onPlayerSucceededFishCatch
onPlayerFailedFishCatch
onPlayerFinishQTE
onPlayerToggledShopMenu
onPlayerBoughtShopItem
onPlayerPlayedEmote
onPlayerEnteredVehicle
onPlayerExitedVehicle
onPlayerPressedButton
onPlayerReleasedButton
onUiRequestResponded
onPlayerProductPurchased
onPlayerMembershipChanged
onPurchasePromptClosed
doPeriodicSave
```

## ClientOptions (136)

```ts
canChange: boolean
blockReach: number
ezBridging: boolean
ezBridgingGrowMs: number
ezTowering: boolean
ezToweringGrowMs: number
speedMultiplier: number
crouchingSpeed: number
walkingSpeed: number
runningSpeed: number
jumpAmount: number
airJumpCount: number
jumpHoldThrust: { maxUpSpeed: number; force: number; }
bunnyhopMaxMultiplier: number
music: Song
musicVolumeLevel: number
skyBox: string | EarthSkyBox
minChunkAddDist: [number, number]
showPlayersInUnloadedChunks: boolean
useInventory: boolean
useFullInventory: boolean
inventoryColourOverride: string
highlightedHotbarSlots: number[]
canCraft: boolean
canFish: boolean
canPickUpItems: boolean
predictDroppedItems: boolean
playerZoom: number
zoomOutDistance: number
maxPlayerZoom: number
lobbyLeaderboardInfo: LobbyLeaderboardInfo
canCustomiseChar: boolean
defaultBlock: string
cantChangeError: string | CustomTextStyling
cantBreakError: string | CustomTextStyling
cantBuildError: string | CustomTextStyling
touchscreenActionButton: string | CustomTextStyling
strictFluidBuckets: boolean
preserveProtectedFluidSources: boolean
fillBrokenBlocksWithWater: boolean
canUseZoomKey: boolean
canAltAction: boolean
canSeeNametagsThroughWalls: boolean
showBasicMovementControls: boolean
middleTextTop: string | CustomTextStyling | TextWithDisplayOptions
middleTextUpper: string | CustomTextStyling | TextWithDisplayOptions
middleTextLower: string | CustomTextStyling | TextWithDisplayOptions
headerChips: HeaderChip[]
customVariationTitle: string
RightInfoText: string | CustomTextStyling | TextWithDisplayOptions
crosshairText: string | CustomTextStyling
numClosestPlayersVisible: number
showProgressBar: boolean
showKillfeed: boolean
showChatBubbles: boolean
dialogue: Readonly<{ line: DialogueText; speakerName?: string | CustomTextStyling; voice?: SpeechVoice; animateIn?: boolean; }>
chatChannels: { channelName: string; elementContent: string | CustomTextStyling; elementBgColor: string; }[]
creative: boolean
flySpeedMultiplier: number
canPickBlocks: boolean
compassTarget: string | number | number[]
ttbMultiplier: number
inventoryItemsMoveable: boolean
invincible: boolean
maxShield: number
initialShield: number
maxHealth: number
initialHealth: number
healthRegenAmount: number
healthRegenInterval: number
healthRegenStartAfter: number
effectDamageDuration: number
effectSpeedDuration: number
effectDamageReductionDuration: number
effectHealthRegenDuration: number
potionEffectDuration: number
splashPotionEffectDuration: number
arrowPotionEffectDuration: number
cameraTint: [number, number, number, number]
fogChunkDistanceOverride: number
fogBlockDistanceOverride: number
fogColourOverride: string
fogOnSkybox: boolean
secsToRespawn: number
usePlayAgainButton: boolean
autoRespawn: boolean
respawnButtonText: string
useRespawnButton: boolean
killstreakDuration: number
dealingDamageMultiplier: number
dealingDamageHeadMultiplier: number
dealingDamageLegMultiplier: number
dealingDamageDefaultMultiplier: number
gunshotOrigin: GunshotOrigin
receivingDamageMultiplier: number
isReceivingDamageCooldownGlobal: boolean
horizontalKnockbackMultiplier: number
verticalKnockbackMultiplier: number
stompDamageMultiplier: number
stompDamageRadius: number
crouchMobDetectionRadiusMultiplier: number
droppedItemScale: number
movementBasedFovScale: number
airFrictionScale: number
groundFrictionScale: number
airAccScale: number
airMomentumConservation: boolean
airKeepsSurfaceVelocity: boolean
gravityMultiplier: number
bounciness: number
canClimbWalls: boolean
canCrouch: boolean
fallDamage: boolean
auraPerLevel: number
maxAuraLevel: number
proximityFadeDistance: number
proximityFadeMinOpacity: number
forcedCameraDirection: [number, number, number]
forcedCameraDirectionTransitionMs: number
cameraRoll: number
cameraRollTransitionMs: number
cameraRotationOffset: [number, number, number]
cameraPositionOffset: [number, number, number]
gameCamera: CameraSettings
spectatingPlayer: string
lightingOverride: boolean
skyLightColourOverride: string
ambientLightColourOverride: string
visionMinLightColour: string
heldLightColourOverride: string
heldLightRangeOverride: number
heldLightConeAngleOverride: number
hideCoordinates: boolean
canRecordReplays: boolean
groundArrowPath: { target: [number, number, number]; colour?: string; }
customButtons: CustomButtonsType
```

## OtherEntitySettings (19)

```ts
opacity: number
zIndex: 0 | 1
overlayColour: string
canAttack: boolean
canSee: boolean
interactable: boolean
interactionPrompt: string | CustomTextStyling
showDamageAmounts: boolean
lockHeadToBody: boolean
killfeedColour: string
meshScaling: EntityMeshScalingMap
colorInLobbyLeaderboard: ColourOrGradient
lobbyLeaderboardValues: LobbyLeaderboardValues
lobbyLeaderboardTags: ChatTags
nameTagInfo: NameTagInfo
hasPriorityNametag: boolean
alwaysInInterest: boolean
multilineTextBox: MultilineTextBox
nameColour: "default" | "yellow" | "lime" | "green" | "aqua" | "cyan" | "blue" | "purple" | "pink" | "red" | "orange"
```

## MobSettings (66)

```ts
variation: MobVariation<TMobType>
name: string
maxHealth: number
initialHealth: number
idleSound: string | null
attackSound: string | null
secondaryAttackSound: string | null
hurtSound: string | null
onDeathItemDrops: readonly MobItemDrop[]
onDeathParticleTexture: string
onDeathAura: number
baseWalkingSpeed: number
baseRunningSpeed: number
walkingSpeedMultiplier: number
runningSpeedMultiplier: number
jumpCount: number
baseJumpImpulseXZ: number
baseJumpImpulseY: number
jumpMultiplier: number
runAwayRadius: number
chaseRadius: number
territoryRadius: number
hostilityRadius: number
stoppingRadius: number
attackInterval: number
attackRadius: number
secondaryAttackRadius: number
attackDamage: number
secondaryAttackDamage: number
isReceivingDamageCooldownGlobal: boolean
knockbackReceivedMultiplier: number
attackImpulse: number
secondaryAttackImpulse: number
rangedAttackInaccuracy: number
burstAttackInfo: MobBurstAttackInfo | null
secondaryBurstAttackInfo: MobBurstAttackInfo | null
heldItemName: ItemName | null
heldItemEnchantmentTier: EnchantmentTier | null
armour: MobArmour
attackItemName: ItemName | null
secondaryAttackItemName: ItemName | null
swingArmOnAttack: boolean
swingArmOnSecondaryAttack: boolean
attackEffectName: string | null
attackEffectDuration: number
warpTargetSpecialAttackInfo: MobWarpTargetSpecialAttackInfo | null
combatTetherInfo: MobCombatTetherCombatInfo | null
evadeInfo: MobEvadeInfo | null
chargeSpecialAttackInfo: MobChargeSpecialAttackInfo | null
tameInfo: Readonly<MobTameInfo> | null
onTamedHealthMultiplier: number
petInfo: Readonly<MobPetInfo>
ownerDbId: PlayerDbId | null
minFollowingRadius: number
maxFollowingRadius: number
isRideable: boolean
healthRegen: MobHealthRegenSettings | null
ridingSpeedMult: number
bridgeInfo: MobBridgeInfo | null
walkingSlideInfo: MobSlideInfo | null
runningSlideInfo: MobSlideInfo | null
walkingJumpInfo: MobJumpInfo | null
runningJumpInfo: MobJumpInfo | null
walkingRandomFacingInfo: MobRandomFacingInfo | null
runningRandomFacingInfo: MobRandomFacingInfo | null
metaInfo: string
```
