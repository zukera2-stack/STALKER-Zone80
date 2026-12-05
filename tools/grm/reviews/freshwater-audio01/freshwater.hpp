// Zone80-only freshwater ambient mix; no global overrides.
class CfgSoundShaders
{
    class Z80_Freshwater_River_Shader
    {
        samples[] = {{"z\zone80\data\sound\river.ogg",1}};
        volume = "((coast factor [0.01,0.30]) + ((1 - (coast factor [0.01,0.30])) * sea * 0.25)) * (altitudeGround factor [45,5])";
    };
    class Z80_Freshwater_Frogs_Shader
    {
        samples[] = {{"z\zone80\data\sound\frogs.ogg",1}};
        volume = "(coast factor [0.01,0.30]) * (altitudeGround factor [45,5]) * (((daytime factor [0.15,0.19]) * (daytime factor [0.32,0.27])) + ((daytime factor [0.75,0.80]) * (daytime factor [0.95,0.89])))";
    };
};
class CfgSoundSets
{
    class Z80_Freshwater_River_Set
    {
        soundShaders[] = {"Z80_Freshwater_River_Shader"};
        volumeFactor = 0.32;
        spatial = 0;
        loop = 1;
    };
    class Z80_Freshwater_Frogs_Set
    {
        soundShaders[] = {"Z80_Freshwater_Frogs_Shader"};
        volumeFactor = 0.22;
        spatial = 0;
        loop = 1;
    };
};
