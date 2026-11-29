using GameRealisticMap;
using GameRealisticMap.Configuration;
using GameRealisticMap.Osm;
using GameRealisticMap.Satellite;
using Pmad.HugeImages;
using Pmad.HugeImages.Storage;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;

static class Probe
{
    const int N=32, Tile=16, Step=4;
    static void Check(bool yes,string msg){if(!yes)throw new InvalidOperationException(msg);}
    static Rgba32 Fixture(int c,int r) => new((byte)(2*c+2*r),(byte)(4*c),(byte)(4*r),255);
    // Synthetic PixelIsArea raster: one half-cell of halo at each relevant edge.
    // Pixel centers: x=-2+4*c; y=126-4*r; target GRM nodes x=4*c, y=4*(31-r).
    static Rgba32 Sample(int x,int y)
    {
        Check(x>=0&&x<N&&y>=0&&y<N,"outside sample footprint");
        int r=N-1-y;
        var a=Fixture(x,r); var b=Fixture(x+1,r); var c=Fixture(x,r+1); var d=Fixture(x+1,r+1);
        return new((byte)((a.R+b.R+c.R+d.R)/4),(byte)((a.G+b.G+c.G+d.G)/4),(byte)((a.B+b.B+c.B+d.B)/4),255);
    }
    static Rgba32 Expected(int x,int y) => new((byte)(2*x+2*(N-1-y)+2),(byte)(4*x+2),(byte)(4*(N-1-y)+2),255);
    static async Task<Rgba32[]> Run(int x0,int y0,int size)
    {
        using var storage=new MemoryHugeImageStorage();
        var catalog=new DenyCatalog();
        var area=TerrainAreaUTM.CreateFromCenter("0, 0",Step,size);
        var context=new BuildContext(catalog,null!,area,new NoneOsmDataSource(),new MapProcessingOptions(),storage);
        using var huge=new HugeImage<Rgba32>(storage,"synthetic",new Size(size,size));
        foreach(var part in huge.Parts)
        {
            using var token=await part.AcquireAsync();
            var img=token.GetImageReadWrite();
            for(int r=0;r<part.RealRectangle.Height;r++)
                for(int c=0;c<part.RealRectangle.Width;c++)
                    img[c,r]=Sample(x0+part.RealRectangle.X+c,y0+size-1-part.RealRectangle.Y-r);
        }
        var injected=new RawSatelliteImageData(huge);
        context.SetData(injected);
        var got=await context.GetDataAsync<RawSatelliteImageData>();
        Check(ReferenceEquals(got,injected)&&ReferenceEquals(context.GetData<RawSatelliteImageData>(),injected),"native context mismatch");
        Check(catalog.Calls==0,"unexpected builder lookup");
        var arr=new Rgba32[size*size];
        foreach(var part in got.Image.Parts)
        {
            using var token=await part.AcquireAsync();
            var img=token.GetImageReadWrite();
            for(int r=0;r<part.RealRectangle.Height;r++)
                for(int c=0;c<part.RealRectangle.Width;c++)
                {
                    int col=part.RealRectangle.X+c,row=part.RealRectangle.Y+r;
                    var px=img[c,r]; Check(px.Equals(Expected(x0+col,y0+size-1-row)),"color/orientation mismatch");
                    arr[row*size+col]=px;
                }
        }
        try { await context.GetDataAsync<Other>(); throw new Exception("missing-data guard failed"); }
        catch(NotSupportedException) {}
        Check(catalog.Calls==1,"unexpected denied count");
        return arr;
    }
    static async Task Main()
    {
        var whole=await Run(0,0,N);
        int matched=0;
        for(int sy=0;sy<2;sy++)for(int sx=0;sx<2;sx++)
        {
            var tile=await Run(sx*Tile,sy*Tile,Tile);
            for(int row=0;row<Tile;row++)for(int col=0;col<Tile;col++)
            { int gr=(1-sy)*Tile+row,gc=sx*Tile+col;Check(tile[row*Tile+col].Equals(whole[gr*N+gc]),"tile seam mismatch");matched++; }
        }
        Check(matched==N*N,"coverage mismatch");
        // Adjacent row/column transitions are exactly one sample apart, not duplicated.
        int edges=0;
        for(int i=0;i<N;i++){Check(whole[i*N+Tile].G-whole[i*N+Tile-1].G==4,"EW seam");Check(whole[Tile*N+i].B-whole[(Tile-1)*N+i].B==4,"NS seam");edges+=2;}
        bool reject=false;try{Sample(-1,0);}catch(InvalidOperationException){reject=true;}Check(reject,"out of bounds accepted");
        Console.WriteLine($"PASS native RawSatelliteImageData/BuildContext 5 contexts; whole_vs_tiles={matched}; seam_controls={edges}; forbidden_builder_denied=5; orientation=PASS; halo=synthetic; no real generation");
    }
    sealed class Other {}
    sealed class DenyCatalog:IBuidersCatalog
    {
        public int Calls;
        public void Register<T>(IDataBuilder<T> builder) where T:class => throw new NotSupportedException();
        public IDataBuilder<T> Get<T>() where T:class {Calls++;throw new NotSupportedException("no builders allowed");}
        public IEnumerable<TResult> VisitAll<TResult>(IDataBuilderVisitor<TResult> visitor)=>throw new NotSupportedException();
        public IEnumerable<T> GetOfType<T>(IContext ctx,Func<Type,bool>? filter=null) where T:class=>throw new NotSupportedException();
        public IEnumerable<object> GetAll(IContext ctx)=>throw new NotSupportedException();
    }
}
