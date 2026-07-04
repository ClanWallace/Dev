# Developer Guide

# **Current State**

We are in the process of fixing a bug in the **FoundAdventureLabs**.gsk GSAK macro. It was incorrectly setting the Action to ‘Award’ in the CW.FoundLabStages table. They must all be set to ‘Create’ initially (The default), otherwise, these Adventure Labs (AdLabs) would never be created and are currently skipped so far.

This SQL was the culprit

| \# Update Actions 	$S=Sqlite("sql","UPDATE CW.FoundLabStages SET Action \= CASE WHEN LabImage \= '' AND NOT EXISTS (SELECT 1 FROM Caches WHERE GUID \= LabId AND CacheType \= 'Q') THEN 'Award' WHEN EXISTS (SELECT 1 FROM Caches WHERE GUID \= LabId AND CacheType \= 'Q' AND Lock \= 1\) THEN 'Locked' WHEN EXISTS (SELECT 1 FROM Caches WHERE GUID \= LabId AND CacheType \= 'Q' AND Lock \= 0\) THEN 'Update' ELSE Action END") |
| :---- |

Which has been updated to this

| 	$S=Sqlite("sql","UPDATE CW.FoundLabStages SET Action \= CASE WHEN EXISTS (SELECT 1 FROM Caches WHERE GUID \= LabId AND CacheType \= 'Q' AND Lock \= 1\) THEN 'Locked' WHEN EXISTS (SELECT 1 FROM Caches WHERE GUID \= LabId AND CacheType \= 'Q' AND Lock \= 0\) THEN 'Update' ELSE 'Create' END;") |
| :---- |

This means that any additional Labs that have been ‘awarded’ to the user as a Find, but are not available in the API or the Adventure web page, must be created in the Adventure Finds database.

To assist in finding the best solution to this, I will make the necessary files available in a Github repository.

For GSAK macro language, refer to [Command/Functions by Alpha](https://gsak.net/help/hs21007.htm#macsummary) and [SQLite Functions](https://gsak.net/help/hs23810.htm).

# **Code Flow**

## **CW Library of Subroutines**

Each macro in my CW Workflow shares common subroutines (subs) by including my [Lib macro](https://github.com/ClanWallace/Dev/raw/refs/heads/main/AppData/Macros/CW/Lib.gsk). You will need to refer to this file for certain subs called from other macros.

## **Persistent State**

A separate folder, CWuser, is created during setup, to store any data that needs to persist between macro runs.

This is required because the CWuser folder is not overwritten when a new install file is run by the user.

### *CW Database*

I use this for any table data that I do not want to create in a GSAK database.

### *Global State*

All macros share this [cwall.xml](https://github.com/ClanWallace/Dev/raw/refs/heads/main/AppData/Macros/CWuser/cwAll.xml) file.

### *Macro State*

Each individual macro has its own settings file. In this case, [FoundAdventureLabs.xml](https://github.com/ClanWallace/Dev/raw/refs/heads/main/AppData/Macros/CWuser/FoundAdventureLabs.xml).

## **CW Menu**

All my macros in the CW Workflow are controlled by the [CW Menu](https://raw.githubusercontent.com/ClanWallace/Dev/refs/heads/main/AppData/Macros/CW.gsk) (Which does not need to be scanned for this problem).

## **Found Adventure Labs**

The [FoundAdventureLabs macro](https://github.com/ClanWallace/Dev/raw/refs/heads/main/AppData/Macros/CW/FoundAdventureLabs.gsk) is selected by the user.

* They set their preferences and then select the ‘Update Adventure Lab Finds’ button.  
* Their browser is opened, displaying their AdLab Finds.  
* My [Extension](https://github.com/ClanWallace/Dev/raw/refs/heads/main/Extension/foundlabs.js) (may need to scan) creates a button on that page, which they select to export [labfinds.csv](https://github.com/ClanWallace/Dev/raw/refs/heads/main/labfinds.csv).  
* They return to GSAK, click OK, and the macro imports the CSV to create the CW.FoundLabStages table.  
* Any Adventure GUIDs that are in this table that are not in the AdventureFinds database are captured.  
* The Adventure database, (updated with the [Missing Adventures](https://github.com/ClanWallace/Dev/raw/refs/heads/main/AppData/Macros/CW/MissingAdventures.gsk) (No need to scan) macro), is then checked for any of these AdLabs, and copied across to the AdventureFinds database, to save having to recreate them.  
* CW.FoundLabStages Action is now updated (Create, Update, Locked). Locked means they can be skipped in the next processes.  
* The embedded [Python Server is started](https://github.com/ClanWallace/Dev/raw/refs/heads/main/AppData/Macros/CW/python/start_server.bat) (No need to scan).  
* A loop to create any missing AdLabs then commences.  
* The CreateAdventureLabs sub is quite complex, using various means to get the data to create the missing AdLabs.  
  * If the Action is Create, it has always been a bulletproof proven method for my users.  
  * The problem was Actions set to Award  
  * It has helper subs, such as CreateMissingLabStage, CreateArchivedAdventure and RepairAdventureLabs  
* Once all the AdLabs have been created, the BulkUpdate sub locks all the found Labs and also locks the parent Adventure waypoint if all its Lab stages have been locked (Found).

So the focus is to ensure that all Adventure Labs are created, plus any remaining Labs that have been awarded, and that the bulk update continues to function correctly (I don’t think there will be any issues here).

