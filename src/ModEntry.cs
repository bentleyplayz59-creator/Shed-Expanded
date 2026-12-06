using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using StardewModdingAPI;
using StardewModdingAPI.Events;
using StardewValley.GameData.Buildings;
using xTile;

namespace BentleyPlayz.ShedExpanded;

internal sealed class ModEntry : Mod
{
    private const string BuildingId = "BentleyPlayz.ShedExpanded";
    private const string UpgradedBuildingId = "BentleyPlayz.ShedExpandedPlus";
    private const string PaintDataValue = "Building/-45 -10/Roof/-20 5/Trim/-25 0";
    private string? textureAssetKey, paintMaskAssetKey, upgradedTextureAssetKey, upgradedPaintMaskAssetKey;

    public override void Entry(IModHelper helper)
    {
        this.textureAssetKey = GetTextureAssetKey(helper, "content/ShedExpanded.png");
        this.paintMaskAssetKey = this.textureAssetKey + "_PaintMask";
        this.upgradedTextureAssetKey = GetTextureAssetKey(helper, "content/ShedExpandedPlus.png");
        this.upgradedPaintMaskAssetKey = this.upgradedTextureAssetKey + "_PaintMask";
        helper.Events.Content.AssetRequested += this.OnAssetRequested;
        helper.Events.GameLoop.GameLaunched += this.OnGameLaunched;
        this.Monitor.Log("Shed Expanded loaded. Tier 1: 9x5 exterior / 21x15 interior. Tier 2: 10x6 exterior / 25x18 interior.", LogLevel.Info);
    }

    private static string GetTextureAssetKey(IModHelper helper, string path)
    {
        string name = helper.ModContent.GetInternalAssetName(path).Name;
        return name.EndsWith(".png", StringComparison.OrdinalIgnoreCase) ? name[..^4] : name;
    }

    private void OnAssetRequested(object? sender, AssetRequestedEventArgs e)
    {
        if (e.NameWithoutLocale.IsEquivalentTo("Maps/BentleyPlayz_ExpandedShed"))
            e.LoadFromModFile<Map>("content/Maps/BentleyPlayz_ExpandedShed.tmx", AssetLoadPriority.Medium);
        else if (e.NameWithoutLocale.IsEquivalentTo("Maps/BentleyPlayz_ExpandedShedPlus"))
            e.LoadFromModFile<Map>("content/Maps/BentleyPlayz_ExpandedShedPlus.tmx", AssetLoadPriority.Medium);
        else if (e.NameWithoutLocale.IsEquivalentTo("Data/Buildings"))
        {
            e.Edit(asset =>
            {
                var buildings = asset.AsDictionary<string, BuildingData>().Data;
                buildings[BuildingId] = new BuildingData
                {
                    Name = "Expanded Shed",
                    Description = "A larger shed with a 21 by 15 tile interior.",
                    Texture = this.textureAssetKey!,
                    Builder = "Robin",
                    BuildDays = 2,
                    BuildCost = 0,
                    Size = new Point(9, 5),
                    HumanDoor = new Point(4, 4),
                    CollisionMap = "XXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX\nXXXXXXXXX",
                    IndoorMap = "BentleyPlayz_ExpandedShed",
                        IndoorMapType = "StardewValley.Locations.DecoratableLocation",
                };
                buildings[UpgradedBuildingId] = new BuildingData
                {
                    Name = "Upgraded Expanded Shed",
                    Description = "An upgraded shed with a 25 by 18 tile interior.",
                    Texture = this.upgradedTextureAssetKey!,
                    Builder = "Robin",
                    BuildDays = 2,
                    BuildCost = 0,
                    Size = new Point(10, 6),
                    HumanDoor = new Point(5, 5),
                    CollisionMap = "XXXXXXXXXX\nXXXXXXXXXX\nXXXXXXXXXX\nXXXXXXXXXX\nXXXXXXXXXX\nXXXXXXXXXX",
                    BuildingToUpgrade = BuildingId,
                    IndoorMap = "BentleyPlayz_ExpandedShedPlus",
                    IndoorMapType = "StardewValley.Locations.DecoratableLocation",
                };
            });
        }
        else if (e.NameWithoutLocale.IsEquivalentTo("Data/PaintData"))
        {
            e.Edit(asset =>
            {
                var data = asset.AsDictionary<string, string>().Data;
                data[BuildingId] = PaintDataValue;
                data[UpgradedBuildingId] = PaintDataValue;
                this.Monitor.Log("Registered paint data for both shed tiers.", LogLevel.Info);
            });
        }
    }

    private void OnGameLaunched(object? sender, GameLaunchedEventArgs e)
    {
        this.ValidatePaintAssets(BuildingId, this.textureAssetKey!, this.paintMaskAssetKey!);
        this.ValidatePaintAssets(UpgradedBuildingId, this.upgradedTextureAssetKey!, this.upgradedPaintMaskAssetKey!);
    }

    private void ValidatePaintAssets(string id, string textureKey, string maskKey)
    {
        try
        {
            var data = this.Helper.GameContent.Load<Dictionary<string, string>>("Data/PaintData");
            if (data.TryGetValue(id, out string? value))
                this.Monitor.Log($"Paint-data lookup PASS for '{id}': {value}", LogLevel.Info);
            else
                this.Monitor.Log($"Paint-data lookup FAILED: no '{id}' entry.", LogLevel.Error);
            Texture2D exterior = this.Helper.GameContent.Load<Texture2D>(textureKey);
            Texture2D mask = this.Helper.GameContent.Load<Texture2D>(maskKey);
            if (exterior.Width != mask.Width || exterior.Height != mask.Height)
            {
                this.Monitor.Log($"Paint-mask size mismatch for '{id}': exterior={exterior.Width}x{exterior.Height}, mask={mask.Width}x{mask.Height}.", LogLevel.Error);
                return;
            }
            var pixels = new Color[mask.Width * mask.Height];
            mask.GetData(pixels);
            int walls = 0, roof = 0, trim = 0;
            foreach (Color pixel in pixels)
            {
                if (pixel == Color.Red) walls++;
                else if (pixel == Color.Lime) roof++;
                else if (pixel == Color.Blue) trim++;
            }
            this.Monitor.Log($"Paint-mask lookup PASS for '{id}': {mask.Width}x{mask.Height}; exact markers red={walls}, lime={roof}, blue={trim}.", LogLevel.Info);
            if (walls == 0 || roof == 0 || trim == 0)
                this.Monitor.Log($"Paint-mask validation FAILED for '{id}': a paint channel is missing.", LogLevel.Error);
        }
        catch (Exception ex)
        {
            this.Monitor.Log($"Paint asset validation FAILED for '{id}'. Texture='{textureKey}', mask='{maskKey}'. {ex}", LogLevel.Error);
        }
    }
}
