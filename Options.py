from typing import Dict, Any

from Options import Toggle, Range, Choice, ItemSet, OptionSet, PerGameCommonOptions, FreeText, Visibility, \
    OptionGroup, StartInventoryPool, OptionError
from dataclasses import dataclass

from .MegaMixCollection import MegaMixCollections
from .MegaMixSongData import SONG_DATA
from Utils import is_iterable_except_str


class MegaMixSongSet(ItemSet):
    """For options that expect songs, map IDs to their name before verify. 1 becomes Love is War [1]"""

    @staticmethod
    def song_id_to_name(song_id: int) -> str:
        candidates = [name for name, data in SONG_DATA.items() if data.songID == song_id]
        if len(candidates) > 1:
            raise OptionError(f"Multiple candidates found for ID {song_id}. This player or all players should specify it by its full name."
                              f"\nCandidates: {candidates}")
        elif len(candidates) == 0:
            raise OptionError(f"Could not find song with ID {song_id}.")
        return candidates[0]

    @classmethod
    def from_text(cls, text: str):
        if text.isdigit():
            return cls.from_text(cls.song_id_to_name(int(text)))
        return super().from_text(text)

    @classmethod
    def from_any(cls, data: Any):
        if is_iterable_except_str(data):
            for i, v in enumerate(data):
                if type(v) is int or (type(v) is str and v.isdigit()):
                    data[i] = cls.song_id_to_name(int(v))
            return cls(data)
        if type(data) is int:
            return cls.from_text(str(data))
        return cls.from_text(str(data))


class StartingSongs(Range):
    """The number of songs that will be automatically unlocked at the start of a run."""
    range_start = 3
    range_end = 10
    default = 5
    display_name = "Starting Song Count"


class AdditionalSongs(Range):
    """The total number of songs that will be placed in the randomisation pool.
    - This does not count any Starting Songs or the Goal Song.
    - The final song count may be lower due to other settings.

    Given the large range, "random" is not recommended. If you have a 500+ check seed, this is why.
    At a pace of 4 minutes per song (fails, death links, traps, etc.), expect to clear 15 songs/30 checks an hour.
    """
    range_start = 15
    range_end = 3900
    default = 40
    display_name = "Additional Song Count"


class DuplicateSongPercentage(Range):
    """
    After placing required items (Leeks and songs), the percentage of remaining filler slots to become duplicate song items.
    Duplicate songs are progressive like their original but classified as Useful thus out of logic and may speed up completion time.
    """
    range_start = 0
    range_end = 100
    default = 50
    display_name = "Duplicate Song Percentage"


class AllowMegaMixDLCSongs(Toggle):
    """Whether Extra Song Pack DLC Songs can be chosen as randomised songs."""
    display_name = "Allow Extra Song Pack DLC Songs"


class DifficultyModeMin(Choice):
    """Select songs that are in this difficulty and greater.
    Note: All difficulties will be available in-game."""
    display_name = "Difficulty Min"
    option_Easy = 0
    option_Normal = 1
    option_Hard = 2
    option_Extreme = 3
    option_ExExtreme = 4
    default = 0


class DifficultyModeMax(DifficultyModeMin):
    """Select songs that are in this difficulty and lower.
    Note: All difficulties will be available in-game."""
    display_name = "Difficulty Max"
    default = 4


class DifficultyRatingMin(Range):
    """Select songs that have a star rating of this or higher within the difficulty range. Divided by 10, rounded to nearest .5.
    Note: All difficulties will be available in-game."""
    display_name = "Star Rating Min"
    range_start = 10
    range_end = 100
    default = 10


class DifficultyRatingMax(DifficultyRatingMin):
    """Select songs that have a star rating of this or lower within the difficulty range. Divided by 10, rounded to nearest .5.
    Note: All difficulties will be available in-game."""
    display_name = "Star Rating Max"
    default = 80


class ScoreGradeNeeded(Choice):
    """Completing a song on any difficulty will require a grade of this value or higher in order to unlock items.
    Accuracy required is based on the song's difficulty (Easy, Normal, Hard, etc.)
    A Perfect requires a full combo, regardless of accuracy.
    A Cheap is completing a song with less than a Standard clear.
    """
    display_name = "Grade Needed"
    option_Cheap = 1
    option_Standard = 2
    option_Great = 3
    option_Excellent = 4
    option_Perfect = 5
    default = 2


class GoalMode(Choice):
    """How the Goal Song is unlocked.

    Leeks: The original mode where you collect Leeks from the item pool.
    Percent: Reach a percentage of checks done. More room in the item pool for other things.
    """
    display_name = "Goal Mode"
    option_Leeks = 0
    option_Percentage = 1


class TotalLeeksAvailable(Range):
    """If Goal Mode is Leeks, the percentage of Leeks to add to the pool based on the total number of Starting and Additional Songs.
    A higher available Leek percentage leads to more consistent game lengths, but individual Leeks will be less important.

    Example: (5 Starting + 40 Additional Songs) * 20% Leeks Total = 9 Leeks will be available

    Recommended values are between 10 and 40.
    WARNING: Higher values, especially 100, are more suited for solo seeds to replicate the console progression experience.
    """
    range_start = 10
    range_end = 100 # As 100 is approached this greatly puts pressure on progression balancing and slows gen down.
    default = 20
    display_name = "Leek Percentage"


class LeeksRequiredPercentage(Range):
    """If Goal Mode is Leeks, the percentage of available Leeks in the item pool that are needed to unlock the Goal Song.

    Example: (5 Starting + 40 Additional Songs) * 20% Leeks Total * 80% Leeks Needed = 7 out of 9 Leeks needed to goal"""
    range_start = 50
    range_end = 100
    default = 80
    display_name = "Leek Percentage Needed to Win"


class GoalPercentage(Range):
    """If Goal Mode is Percentage, the percentage of checks done to unlock the Goal Song.
    - Highly influenced by rooms that use collect or send_location.
    - The Duplicate Songs option will be capped to 15%.
    """
    display_name = "Goal Percentage"
    range_start = 50
    range_end = 100
    default = 60


class GoalSongs(MegaMixSongSet):
    """Guarantee one song listed here as the final Goal Song.
    - Difficulty options are ignored.
    - If a Goal Song is also in the Starting Inventory, it will not be chosen as a Goal Song.

    Use "Export Datapackage" from the Archipelago Launcher and see the game's section for song item names and groups.
    Song IDs are also accepted. Example: 1 for Love is War [1]"""
    display_name = "Goal Song"


class IncludeSongsPercentage(Range):
    """The percentage of the seed reserved for Include Songs.
    - At 50% a 100 song seed will reserve up to 50 Include Songs.
    - If all Include Songs can fit in the given percent they will all appear.
    - Non-Exclude Songs that are not selected stay in the song pool and can still appear.
    - Include and Exclude a song to remove it from the song pool completely if not selected."""
    range_start = 0
    range_end = 100
    default = 100
    display_name = "Include Songs Percentage"


class IncludeSongs(MegaMixSongSet):
    """Songs listed here will be guaranteed to be included as part of the seed.
    - Difficulty options are ignored for these songs.
    - If you want these songs immediately, use start_inventory instead.

    Use "Export Datapackage" from the Archipelago Launcher and see the game's section for song item names and groups.
    Song IDs are also accepted. Example: 1 for Love is War [1]"""
    display_name = "Include Songs"


class ExcludeSongs(MegaMixSongSet):
    """Songs listed here and not previously chosen as a Goal or Include will be excluded from being a part of the seed.
    This is recommended instead of exclude_locations which would allow songs to appear but with guaranteed filler checks.

    Use "Export Datapackage" from the Archipelago Launcher and see the game's section for song item names and groups.
    Song IDs are also accepted. Example: 1 for Love is War [1]"""
    display_name = "Exclude Songs"
    #default = {"-Archipelago Randomizer Enabled- [144]", "Ievan Polkka (Tutorial) [700]"}


class ModData(FreeText):
    """To play with mod songs, set the output of the Mega Mix JSON Generator here.
    If the line ends with ": 50" or similar, remove it."""
    display_name = "MegaMixModData"
    default = ''
    visibility = Visibility.template | Visibility.spoiler


class TrapsEnabled(OptionSet):
    """Control which Traps can be placed in the item pool.
    It is highly recommended to add the "Traps" item group to non_local_items."""
    display_name = "Traps Enabled"
    valid_keys = {trap for trap in MegaMixCollections.trap_items.keys()}
    default = valid_keys


class TrapPercentage(Range):
    """
    After placing required items and duplicate songs, the percentage of remaining filler slots to become traps.
    If Duplicate Song Percentage is at 100, this option has no effect.
    """
    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 50


class ProgressiveHP(Range):
    """
    Divide the HP bar into items and start with 1/X HP. The rest go into the item pool.
    - There may be less based on free space after adding Leeks and Songs.
    - Non-lethal Death Link applies to max available HP
    - For finer control use "Progressive HP" in start_inventory or start_inventory_from_pool

    WARNING: The logic for this is needing full HP for the Goal Song.
    """
    range_start = 1
    range_end = 20
    default = 1
    display_name = "Progressive HP"


megamix_option_groups = [
    OptionGroup("Game Length", [
        StartingSongs,
        AdditionalSongs,
        DuplicateSongPercentage,
        GoalMode,
        GoalPercentage,
        TotalLeeksAvailable,
        LeeksRequiredPercentage,
    ]),
    OptionGroup("Song Choice", [
        AllowMegaMixDLCSongs,
        GoalSongs,
        IncludeSongsPercentage,
        IncludeSongs,
        ExcludeSongs,
        ModData, # hidden by visibility property
    ]),
    OptionGroup("Song Difficulty", [
        ScoreGradeNeeded,
        DifficultyModeMin,
        DifficultyModeMax,
        DifficultyRatingMin,
        DifficultyRatingMax,
    ]),
    OptionGroup("Game Modifiers", [
        ProgressiveHP,
        TrapPercentage,
        TrapsEnabled,
    ]),
]


@dataclass
class MegaMixOptions(PerGameCommonOptions):
    allow_megamix_dlc_songs: AllowMegaMixDLCSongs
    duplicate_song_percentage: DuplicateSongPercentage
    starting_song_count: StartingSongs
    additional_song_count: AdditionalSongs
    song_difficulty_min: DifficultyModeMin
    song_difficulty_max: DifficultyModeMax
    song_difficulty_rating_min: DifficultyRatingMin
    song_difficulty_rating_max: DifficultyRatingMax
    grade_needed: ScoreGradeNeeded
    goal_mode: GoalMode
    leek_count_percentage: TotalLeeksAvailable
    leek_win_count_percentage: LeeksRequiredPercentage
    goal_percentage: GoalPercentage
    goal_song: GoalSongs
    include_songs_percentage: IncludeSongsPercentage
    include_songs: IncludeSongs
    exclude_songs: ExcludeSongs
    megamix_mod_data: ModData
    traps_enabled: TrapsEnabled
    trap_percentage: TrapPercentage
    progressive_hp: ProgressiveHP
    start_inventory_from_pool: StartInventoryPool


MegaMixPresets: Dict[str, Dict[str, Any]] = {
    "First Time Player": { # A slightly shorter length with easier defaults and various option demos.
        "additional_song_count": 31,
        "allow_megamix_dlc_songs": False,
        "duplicate_song_percentage": 20, # Small demo for out-of-logic, more SAFEs
        "exclude_songs": ["Ievan Polkka (Tutorial) [700]"], # Demo excludes (longest song, players forget where it is)
        "goal_song": ["-Archipelago Randomizer Enabled- [144]"], # 30 seconds, quick, easy, thematical
        "grade_needed": "cheap",
        "include_songs": ["I'll Miku-Miku You (For Reals) [28]"], # Demo includes (shortest song)
        "non_local_items": ['Traps'],
        "priority_locations": ["I'll Miku-Miku You (For Reals) [28]-0", "I'll Miku-Miku You (For Reals) [28]-1"], # Demo/partially avoid common issue of lots of boring finds due to lean location amount
        "song_difficulty_max": "normal",
        "song_difficulty_min": "easy",
        "song_difficulty_rating_max": 40,
        "song_difficulty_rating_min": 10,
        "starting_song_count": 3,
        "trap_percentage": 0,
        #"traps_enabled": [], # Reinforce there are no traps
    },
    "Trap Lover": { # Maximize presence of traps in the pool with a hint of Prog HP
        "duplicate_song_percentage": 0,
        "goal_mode": "percentage",
        "non_local_items": ['Traps'],
        "progressive_hp": 10,
        "start_inventory_from_pool": {"Progressive HP": 4}, # Demo finer Prog HP control
        "starting_song_count": 10,
        "trap_percentage": 100,
    },
}
