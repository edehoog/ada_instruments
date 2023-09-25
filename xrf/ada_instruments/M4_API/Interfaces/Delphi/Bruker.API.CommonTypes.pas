unit Bruker.API.CommonTypes;

interface

uses Types;

type
   TRTAPISpectrumHeaderRec = packed record
      Identifier         : String[25];       // 'Rontec XRay spectrum'
      Version            : longint;          // Version information
      Size               : longint;          // Size in byte
      DateTime           : double;           // Delphi 5.0 version of date and time
      ChannelCount       : longint;          //
      ChannelOffset      : longint;          // First channel index
      CalibrationAbs     : double;           // Energy of first channel
      CalibrationLin     : double;           // keV per channel
      SigmaAbs           : double;           // Sigma^2 energy calibration
      SigmaLin           : double;
      // additional data compared to normal Roentec header
      RealTime           : longint;          // real measure time in ms
      LifeTime           : longint;          // life time in ms
   end;
   PRTAPISpectrumHeaderRec = ^TRTAPISpectrumHeaderRec;

   TRTCalibSettings   = packed record
      Version         : longint;
      Element1        : longint;
      Line1           : PAnsiChar;
      Energy1         : double;
      Element2        : longint;
      Line2           : PAnsiChar;
      Energy2         : double;
      MaxTime         : longint;
   end;
   PRTCalibSettings   = ^TRTCalibSettings;

   TRTCalibResults   = packed record
      Version   : longint;
      CalibLin,
      CalibAbs,
      FWHM,
      Fano      : double;
   end;
   PRTCalibResults   = ^TRTCalibResults;

   TRTDetectorStatus = packed record
      Version     : integer;  // Version of structure, useful for later extensions
      Status      : longint;  // -1=not present, 0=present but inactive, 1=active
      CountRate   : longword; // Current input count rate in cps
      Temperature : integer;  // Current temperature in °C
      CoolingMode : longword; // Cooling mode (0=off, 1=on, 2=max. 3=heating, 4=unknown)
   end;

   TRTSpectrometerStatus = packed record
      Version        : integer; // Version of structure, useful for later extensions
      DetectorStatus : array [0..3] of TRTDetectorStatus;// Detector information
      Status         : longword; // 0=not detected, 1=standby, 2=interlock, 3=stopped, 4=running
      Ready          : boolean;
   end;

   TRTDetectorRanges = packed record
      MaxEnergy         : array [0..7] of integer;
      PulseThroughPut   : array [0..7] of integer;
      EnergyIndexCount  : integer;
      PulseIndexCount   : integer;
   end;
   PRTDetectorRanges =^TRTDetectorRanges;

   TRTHardwareConfiguration = packed record
      Detector          : array [0..3] of integer; // [0..3] is SPU
      EBSD              : boolean;
      Raster            : boolean;
      XrayTube          : integer;
   end;
   PRTHardwareConfiguration = ^TRTHardwareConfiguration;

   TOpenClientOptions = packed record
      Version     : integer;
      GUIMode     : integer;
      StartNew    : boolean;
      TCPHost     : string[64];  // ab Version 2
      TCPPort     : word;        // ab Version 2
   end;
   POpenClientOptions   = ^TOpenClientOptions;

   TRTElementRegion  = packed record
      Element  : LongInt;
      Line     : string[10];	// can be ‘K’, ‘KA’, ‘LA’ ….
      Energy   : double;	   // set element=0 if you want to use a specific energy, if you use element and line it can be ‘0’
      Width    : double;	   // this is factor to enlarge/shrink the region
      R,G,B    : byte;        //
   end;

   TRTHyMapProfileSettings = packed record
      Version          	: integer;  // Version of structure, useful for later extensions, =1 at the moment
      //Element settings
      ElementCount      : integer;
      ElementRegions    : array[0..50] of TRTElementRegion;
      // Map-Options
      ImageFilter       : integer;	// 0=none, 1=smooth, 2=sharpen
      MapFilter         : integer;	// 0=none, 1=average, 2=smooth, 3=automatic
      MapFilterWidth    : integer;	// filter with in pixel 3…19
      ColorMixMethod    : integer;	// 0=standard, 1=enhanced
      Brightness        : Double;	// -1..1
      Gamma             : Double;	// 0..2
      ColorSaturation   : Double;	// 0..2, default should be ‘1’
      AbsoluteScaling   : boolean;
      Normalization     : boolean;
      Deconvolution     : boolean;
   end;

   TMultiPoints = packed record
      X,Y   : cardinal;
   end;
   TMultiPointList   = array[0..8191] of TMultiPoints;
   PMultiPointList   = ^TMultiPointList;


   TSegment = packed record
      Y,XStart : cardinal;
      XCount   : longint;
   end;
   TSegmentList   = array[0..8191] of TSegment;
   PSegmentList   = ^TSegmentList;

   TFeatureData   = packed record   // describes 1 scan feature
      SegmentCount   : integer;
      Segments       : PSegmentList;
   end;

   TFeatureDataList  = array[0..0] of TFeatureData;
   PFeatureDataList  = ^TFeatureDataList;

   TAPICallback   = procedure(Param:PAnsiChar);stdcall;

   TPointArray  = array[0..0] of TPoint;
   PPointArray  = ^TPointArray;

   TPointerArray  = array[0..0] of Pointer;
   PPointerArray  = ^TPointerArray;

   TEBSDIndexingResult = packed record
      MapX, MapY : integer;
      RadonBandCount : integer;
      nIndexedBands  : integer;
      phase          : integer;
      phi1           : double;
      phi            : double;
      phi2           : double;
      RadonQuality   : double;
      MAD            : double;
   end;

   PEBSDIndexingResult = ^TEBSDIndexingResult;

   TEBSDIndexingResultArray = array[0..0] of TEBSDIndexingResult;
   PEBSDIndexingResultArray = ^TEBSDIndexingResultArray;

implementation

end.
