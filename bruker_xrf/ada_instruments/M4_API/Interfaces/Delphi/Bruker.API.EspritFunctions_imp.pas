unit Bruker.API.EspritFunctions_imp;

interface

uses  Types, SysUtils, Bruker.API.CommonTypes, Bruker.API.CommonFunctions_imp;

type
   TRTImageInfoEx = packed record
      Magnification     : longint;
      PixelSizeX        : double;   // mü pro Pixel
      PixelSizeY        : double;
      HighVoltage       : double;   // kV
      WorkingDistance   : double;   // mm
   end;
   PRTImageInfoEx         = ^TRTImageInfoEx;

   TRTEBSDCalibSettings = packed record
      TiltAngle         : integer;
      TiltAzimuthAngle  : integer;
      ScanRotation      : integer;
      WD                : integer;
      DetectorAxis      : integer;
      DetectorTilt      : integer;
      PhosphorSize      : integer;
   end;
   PRTEBSDCalibSettings = ^TRTCalibSettings;

// Read current image device configuration
function ImageGetConfiguration(CID:LongWord;var Width,Height,Average:DWord;var Ch1,Ch2:boolean):longint;stdcall;external csAPILibFile;
// Write current image device configuration
function ImageSetConfiguration(CID:LongWord;Width,Height,Average:DWord;Ch1,Ch2:boolean):longint;stdcall;external csAPILibFile;
// Use external scan engine which triggers our scan generator trough an external signal
function ImageSetExternalScan(CID:LongWord;UseExternalScan:boolean):longint;stdcall;external csAPILibFile;
// Aquire new image and read image data
function ImageAquireImage(CID:LongWord;Ch:longint;ShowProgress:boolean;Buffer:Pointer;var BufSize:longint;ImgInfo:PRTImageInfoEx):longint;stdcall;external csAPILibFile;
// Aquire new image and read image data
function ImageAquireImageEx(CID:LongWord;Ch:longint;Buffer:Pointer;Options:DWord;var BufSize:longint;ImgInfo:PRTImageInfoEx):longint;stdcall;external csAPILibFile;
   // Options     : Bit combination of the following values
   //               cImgAcq_ShowProgress    = 1;
   //               cImgAcq_UpdateSEMData   = 2;

// Read the image field width from scan settings and SEM magnification, microns unit
function ImageGetFieldWidth(CID:LongWord;var FieldWidth:double):longint;stdcall;external csAPILibFile;

// Set drift correction vector
function ImageSetExternalDriftCorrection(CID:LongWord;ShiftX,ShiftY:double):longint;stdcall;external csAPILibFile;

function ImageGetDriftCorrectionActive(CID:LongWord;var Active:boolean):longint;stdcall;external csAPILibFile;

function ImageGetLatestKnownScanPosition(CID:LongWord;var X,Y:integer):longint;stdcall;external csAPILibFile;
function ImageGetScannedSegmentsCount(CID:LongWord;var aCount:int64):longint;stdcall;external csAPILibFile;

// Set electron beam position in image
function ImageSetPoint(CID:LongWord;X,Y:DWord):longint;stdcall;external csAPILibFile;

// functions to deal with point lists
function StartPointListMeasurement(CID:LongWord;SPU:longint;SegmentCount:DWord;LineSegments:PSegmentList;RealTime:DWord):longint;stdcall;external csAPILibFile;
   // CID         : connection identifier
   // SPU         : spectrometer index (1..n)
   // SegmentCount,
   // LineSegments: description of points to measure
   // RealTime:   : acquisition time in ms
function GetPointListSpectrum(CID:LongWord;Index:longint;SpectrumBuf:PRTAPISpectrumHeaderRec;BufSize:longint):longint;stdcall;external csAPILibFile;
   // CID         : connection identifier
   // Index       : spectrum index (1..n)
   // SpectrumBuf : buffer to hold complete spectrum with header (around 20kB), must be allocated by caller
   // BufSize     : size of spectrum buffer
function QuantifyPointListSpectrum(CID:LongWord;Index:longint;MethodName,Params:PAnsiChar;ResultBuf:PAnsiChar;ResultBufSize:longint;SpectrumBuf:PRTAPISpectrumHeaderRec;BufSize:longint):longint;stdcall;external csAPILibFile;
function SavePointListSpectrum(CID:LongWord;Buffer:longint;FileName:PAnsiChar):longint;stdcall;external csAPILibFile;
   // CID         : connection identifier
   // Index       : spectrum index (1..n)
   // FileName    : filename to save to

// functions to deal with object lists
function StartFeatureListMeasurement(CID:LongWord;SPU:longint;FeatureCount:DWord;Features:PFeatureDataList;PixelTimes:PWordArray):longint;stdcall;external csAPILibFile;
function GetFeatureListSpectrum(CID:LongWord;Index:longint;SpectrumBuf:PRTAPISpectrumHeaderRec;BufSize:longint):longint;stdcall;external csAPILibFile;
function QuantifyFeatureListSpectrum(CID:LongWord;Index:longint;MethodName,Params:PAnsiChar;ResultBuf:PAnsiChar;ResultBufSize:longint;SpectrumBuf:PRTAPISpectrumHeaderRec;BufSize:longint):longint;stdcall;external csAPILibFile;
function SaveFeatureListSpectrum(CID:LongWord;Buffer:longint;FileName:PAnsiChar):longint;stdcall;external csAPILibFile;

// functions to communicate with SEM
function SetSEMData(CID:LongWord;Magnification,HighVoltage,WorkingDistance:double):longint;stdcall external csAPILibFile;
function GetSEMData(CID:LongWord;var Magnification,HighVoltage,WorkingDistance:double):longint;stdcall external csAPILibFile;
function SetSEMParameter(CID:LongWord;Params,ValueIDs:PAnsiChar;Values:pDouble):integer;stdcall external csAPILibFile;
function GetSEMParameter(CID:LongWord;Params,ValueIDs:PAnsiChar;Values:pDouble):integer;stdcall external csAPILibFile;
function GetSEMBCData(CID:LongWord;var Brightness,Contrast:double):longint;stdcall external csAPILibFile;
function SetSEMBCData(CID:LongWord;Brightness,Contrast:double):longint;stdcall external csAPILibFile;
function GetSEMProbeCurrent(CID:LongWord;var ProbeCurrent:double):longint; stdcall external csAPILibFile;
function SetSEMProbeCurrent(CID:LongWord;ProbeCurrent:double):longint; stdcall external csAPILibFile;
function GetSEMSpotSize(CID:LongWord;var SpotSize:double):longint; stdcall external csAPILibFile;
function SetSEMSpotSize(CID:LongWord;SpotSize:double):longint; stdcall external csAPILibFile;
function SetSEMDetector(CID:LongWord;Channel:integer;DetectorName:pChar):integer;stdcall; external csAPILibFile;
function GetSEMDetector(CID:LongWord;Channel:integer;DetectorName:pChar;BufSize:integer):integer;stdcall; external csAPILibFile;

function SetSEMStageData(CID:LongWord;XPos,YPos,ZPos,Tilt,Rotation:double):longint;stdcall external csAPILibFile;
function GetSEMStageData(CID:LongWord;var XPos,YPos,ZPos,Tilt,Rotation:double):longint;stdcall external csAPILibFile;
function GetSEMStageRange(CID:LongWord;var Xmin,Xmax,Ymin,Ymax,Zmin,Zmax,Tmin,Tmax,Rmin,Rmax:double):longint;stdcall external csAPILibFile;
function GetSEMStageState(CID:LongWord;var State:longint):longint;stdcall external csAPILibFile;
function GetSEMCapabilities(CID:LongWord;Capabilities:PAnsiChar;BufSize:longint):longint;stdcall external csAPILibFile;
function GetSEMInfo(CID:LongWord;Info:PAnsiChar;BufSize:longint):longint;stdcall external csAPILibFile;
function SetSEMExternalOn(CID:LongWord):longint;stdcall external csAPILibFile;
function SetSEMExternalOff(CID:LongWord):longint;stdcall external csAPILibFile;
function ResetSEMCommunication(CID:LongWord):longint;stdcall external csAPILibFile;
function SwitchSEMOff(CID:LongWord;HVOff,BeamCurrentOff,BeamBlank:boolean):longint;stdcall external csAPILibFile;

// Move EDS detector
function EDSSetDetectorPosition(CID:LongWord;Detector:longint;Position:longint):longint;stdcall external csAPILibFile;
   // Detector    : Detector to be moved ( 1 in most cases )
   // Position    : Position to move to ( 1 = Park position, 2 = Acquisition position )

function EDSGetDetectorPosition(CID:LongWord;Detector:longint;out Position:longint):longint;stdcall external csAPILibFile;
   // Detector    : Detector to ask for position ( 1 in most cases )
   // Position    : Current position ( 1 = Park position, 2 = Acquisition position )

// Mapping functions
function HyMapStart(CID:LongWord;SPU:longint;PixelTime,RealTime:DWord):longint;stdcall external csAPILibFile;
   // PixelTime   : Dwell time per Pixel in microseconds
   // RealTime    : Acquisition time in s, RealTime=0 does exactly 1 scan

function HyMapStartEx(CID:LongWord;SPU:longint;PixelTime,RealTime:DWord;Region:TFeatureData):longint;stdcall external csAPILibFile;
   // PixelTime   : Dwell time per Pixel in microseconds
   // RealTime    : Acquisition time in s, RealTime=0 does exactly 1 scan
   // Region      : Image region to be mapped

function HyMapStartWithProfile( CID: LongWord; SPU: longint; PixelTime: DWord; Region: TFeatureData; Profile:PAnsiChar): longint; stdcall external csAPILibFile;
   // PixelTime   : Dwell time per Pixel in microseconds
   // RealTime    : Acquisition time in s, RealTime=0 does exactly 1 scan
   // Region      : Image region to be mapped
   // Profile     : XML serialized profile

function HyMapCreateProfile(const MapSettings:TRTHyMapProfileSettings;Profile:PAnsiChar;var BufSize:integer):longint; stdcall external csAPILibFile;
   // MapSettings : Map settings
   // Profile     : XML serialized profile
   // BufSize     : Size of buffer

function SetDataAndProfileToUI( CID: LongWord; DataFileName: PAnsiChar; Profile: PAnsiChar ): longint; stdcall external csAPILibFile;
   // DataFileName: complete name of existing mapping data file
   // Profile     : XML serialized EDS map profile

function GetProfileFromName(CID:LongWord;ProfileName:PAnsiChar;Profile:PAnsiChar;BufSize:integer):longint; stdcall external csAPILibFile;
   // ProfileName : Name of profile
   // Profile     : XML serialized EDS/EBSD profile
   // BufSize     : Size of Buffer

   // Functions to calculate and read 'maximum pixel spectrum'
function HyMapGetMaxPixelSpectrum(CID:LongWord;SpectrumBuffer:PRTAPISpectrumHeaderRec;BufferSize:longint):longint;stdcall external csAPILibFile;
   // SpectrumBuffer : pointer to memory, must have space for one full spectrum
   // BufferSize     : size of the above buffer
function HyMapGetMaxPixelSpectrumFromSegments(CID:LongWord;SpectrumBuffer:PRTAPISpectrumHeaderRec;BufferSize:longint;Region:PFeatureDataList):longint;stdcall external csAPILibFile;
   // SpectrumBuffer : pointer to memory, must have space for one full spectrum
   // BufferSize     : size of the above buffer

   // Function to quantify a 'maximum pixel spectrum', useful for element identification
function HyMapQuantifyMaxPixelSpectrum(CID:LongWord;MethodName,Params:PAnsiChar;ResultBuf:PAnsiChar;ResultBufSize:LongInt):integer;stdcall external csAPILibFile;

function HyMapAutoIdent(CID:LongWord;MethodName:PAnsiChar;ElementBuffer:PAnsiChar;ElementBufSize:integer):integer;stdcall external csAPILibFile;
   // MethodName    : name of method to be used
   // ElementBuffer : buffer to get a list of atomic numbers as result of element identification
   // ElementBufSize : size of element buffer

function HyMapGetImage(CID:LongWord; Format:PAnsiChar;ImgChannel:integer;Buffer:Pointer;var BufferSize:cardinal):LongInt;stdcall external csAPILibFile;
   // Format       : bmp, png, jpeg, tif
   // ImgChannel   : the plane to be shown
   // Buffer       : should be able to save the whole image
   // Buffersize   : input is maximum, output is really used

function HyMapGetElementData(CID:LongWord; ElementIndex:integer;Buffer:Pointer;var BufferSize:cardinal):LongInt;stdcall external csAPILibFile;
   // ElementIndex : the plane to be shown
   // Buffer       : should be able to save the whole image
   // Buffersize   : input is maximum, output is really used

function HyMapGetElementImage(CID:LongWord; Format:PAnsiChar;ElementIndex:integer;Buffer:Pointer;var BufferSize:cardinal):LongInt;stdcall external csAPILibFile;
   // Format       : bmp, png, jpeg, tif
   // ElementIndex : the plane to be shown
   // Buffer       : should be able to save the whole image
   // Buffersize   : input is maximum, output is really used

function HyMapGetMixedMapImage(CID:LongWord; Format:PAnsiChar;Buffer:Pointer;var BufferSize:cardinal):LongInt;stdcall external csAPILibFile;
   // Format       : bmp, png, jpeg, tif
   // Buffer       : should be able to save the whole image
   // Buffersize   : input is maximum, output is really used

function HyMapGUIGetElementImage(CID:LongWord; Format:PAnsiChar;ElementIndex:integer;Buffer:Pointer;var BufferSize:cardinal):LongInt;stdcall external csAPILibFile;
   // Format       : bmp, png, jpeg, tif, raw
   // ElementIndex : the plane to be shown
   // Buffer       : should be able to save the whole image
   // Buffersize   : input is maximum, output is really used

function HyMapGUIGetElementData(CID:LongWord; ElementIndex:integer;Buffer:Pointer;var BufferSize:cardinal):LongInt;stdcall external csAPILibFile;
   // ElementIndex : the plane to be shown
   // Buffer       : should be able to save the whole image
   // Buffersize   : input is maximum, output is really used


function HyMapGUIGetMixedMapImage(CID:LongWord; Format:PAnsiChar;Buffer:Pointer;var BufferSize:cardinal):LongInt;stdcall external csAPILibFile;
   // Format       : bmp, png, jpeg, tif
   // Buffer       : should be able to save the whole image
   // Buffersize   : input is maximum, output is really used

function HyMapSaveImage(CID:LongWord; ImgChannel: integer; aFileName:PAnsiChar):LongInt;stdcall external csAPILibFile;
   // ImgChannel   : the plane to be shown
   // aFileName   : file name

function HyMapSaveElementImage(CID:LongWord; ElementIndex:integer; aFileName:PAnsiChar):LongInt;stdcall external csAPILibFile;
   // ElementIndex : the plane to be shown
   // aFileName    : file name

function HyMapSaveMixedMapImage(CID:LongWord; aFileName:PAnsiChar):LongInt;stdcall external csAPILibFile;
   // aFileName    : file name

function HyMapUpdateImage(CID:LongWord;ImageChannel:longword;ImageChannelName:PAnsiChar;Image:Pointer;Use16bit:boolean;BufferSize:longword):LongInt;stdcall external csAPILibFile;
   // ImageChannel : Image channels that will be changed in Bruker database
   // ImageChannelName : Image channel name for the specified channel
   // Image        : image
   // Use16bit     : boolean
   // Buffersize   : buffersize for image should have the same size as the image in Map acquisition

//-------------------------------------------------------------------------------------
// EBSD functions
//-------------------------------------------------------------------------------------

function EBSDGetAcquisitionProfiles(CID:LongWord;ProfileNames:PAnsiChar;BufSize:longint):longint;stdcall external csAPILibFile;
   // Retrieve the list of predefined  acquisition setups
   // ProfileNames: buffer to store the list information
   // BufSize     : Size of buffer

function EBSDSelectAcquisitionProfile(CID:LongWord;ProfileName:PAnsiChar):longint;stdcall external csAPILibFile;
   // Load a predefined  acquisition setup
   // ProfileName : buffer with profile name to select

function EBSDStartAcquisition(CID:LongWord):longint;stdcall external csAPILibFile;
   // Start EBSD acquisition with selected setup

function EBSDStartAcquisitionWithProfile(CID:LongWord;Profile:PAnsiChar):longint;stdcall external csAPILibFile;
   // Start EBSD acquisition with defined profile data

function EBSDStopAcquisition(CID:LongWord):longint;stdcall external csAPILibFile;
   // Stop EBSD acquisition

function EBSDGetAcquisitionState(CID:LongWord;out CurrentLine,PercentReady,IndexingPercentReady:longint;out AcquisitionRunning,IndexingRunning:boolean):longint;stdcall external csAPILibFile;
   // Retrieve EBSD acquisition state
   // CurrentLine : current acquisition Y -position
   // PercentReady: Current state of Acquisition in %
   // IndexingPercentReady : Current State of Indexing in %
   // AcquisitionRunning   : Is just giving the running state of the Acquisition
   // IndexingRunning      : Is just giving the running state of the Indexing

function EBSDSaveToFile(CID:LongWord;FileName:PAnsiChar;WithEdx,WithPatterns:boolean):longint;stdcall external csAPILibFile;
   // Save EBSD acquisition data to file in Bruker format
   // FileName    : File name for the file to store information (*.bcf)
   // WithEdx     : Saves EDX Data
   // WithPatterns: Saves Patterns

function EBSDExportData(CID:LongWord;BaseFileName:PAnsiChar;ExportOptions:longint):longint;stdcall external csAPILibFile;
   // BaseFileName: Base file name for the result files to export (map images…)
   // ExportOptions: longint representation of export options (Phase=2,IPFX=3,IPFY=4,IPFZ=5,Euler=6)

function EBSDExportDataBuffer(CID:LongWord;Buffer:Pointer;var BufferSize:integer;ExportOptions:longint):longint;stdcall external csAPILibFile;
   // Buffer:Pointer
   // BufferSize:integer
   // ExportOptions: longint representation of export options (Phase=2,IPFX=3,IPFY=4,IPFZ=5,Euler=6)

function EBSDExportResults(CID:LongWord;BaseFileName:PAnsiChar):longint;stdcall external  csAPILibFile;
// BaseFileName: Base file name for the result list (ctf-file) to export

function EBSDGetDetectorPosition(CID:LongWord;out Position:double):longint;stdcall external  csAPILibFile;
   // Retrieve EBSD detector position
   // Position    : Detector position in mm

function EBSDSetDetectorPosition(CID:LongWord;Position,Speed:double):longint;stdcall external  csAPILibFile;
   // Move EBSD detector to specified position
   // Position    : Detector position in mm
   // Speed       : Detector speed in mm/s:

// Acquire pattern images, Buffer returns bitmap stream structure
function EBSDImageAcquireEx(CID:LongWord;Buffer:Pointer;var BufSize:integer;PosX,PosY:integer):integer;stdcall external csAPILibFile;
function EBSDImageAcquireWithPC(CID:LongWord;Buffer:Pointer;var BufSize:integer;PosX,PosY,NFrameAvg:integer; out PCX,PCY,PCL: double):integer;stdcall external csAPILibFile;
function EBSDImageAcquireAndIndex(CID:LongWord;Buffer:Pointer;var BufSize:integer;PosX,PosY,NFrameAvg, MAxRadonBandCount:integer; out phase : integer; out phi1, PHI, phi2: double; out nindexed : integer; out MAD, PQ : double):integer;stdcall external csAPILibFile;

// Acquire pattern images, Buffer returns raw data
function EBSDImageAcquireRawDataFromPosition(CID:LongWord;Buffer:Pointer;var BufSize:integer;PosX,PosY:integer;var Width,Height,PixelBytes:integer):integer;stdcall external csAPILibFile;
function EBSDImageAcquireRawDataFromPositionWithPC(CID:LongWord;Buffer:Pointer;var BufSize:integer;PosX,PosY,NFrameAvg:integer; out PCX,PCY,PCL:double;var Width,Height,PixelBytes:integer):integer;stdcall external csAPILibFile;

// Acquire pattern images, Buffer returns raw data
function EBSDPointListImageAcquireRawDataWithPC(CID:LongWord;Buffer:Pointer;var BufSize:integer;Points:PPointArray;PointCount:integer;nframeAvg:integer;var PCX,PCY,PCL:double;var Width,Height,PixelBytes:integer):integer;stdcall external csAPILibFile;

// Acquire pattern images, Buffer returns bitstream
function EBSDPointListImageAcquireWithPC(CID:LongWord;Buffer:Pointer;var BufSize:integer;Points:PSegmentList;PointCount:integer;nframeAvg:integer;var PCX,PCY,PCL:double;var Width,Height,PixelBytes:integer):integer;stdcall external csAPILibFile;


function EBSDStartCalibration(CID:LongWord;Settings:PRTEBSDCalibSettings):longint;stdcall external  csAPILibFile;
   // Settings include:
   // TiltAngle of the Detector
   // TiltAzimuthAngle of the Detector
   // ScanRotation
   // WD
   // DetectorAxis
   // DetectorTilt
   // PhosphorSize

function EBSDStopCalibration(CID:LongWord):longint;stdcall external  csAPILibFile;
   // Stop EBSD Calibration

function EBSDGetCalibrationState(CID:LongWord;out CurrentLine,PercentReady:longint;out Running:boolean):longint; stdcall external csAPILibFile;
   //CurrentLine  : not yet in use
   //PercentReady : Calibration state in %
   //Running      : Running state of calibration

function EBSDSaveEBSPImageFromPosition(CID:LongWord;aBaseFilename:PAnsiChar;X,Y:longint):longint;stdcall external csAPILibFile;

// Set camera exposure time directly to hardware
function EBSDSetExposureTime(CID:LongWord;ExposureTime:integer):integer;stdcall external csAPILibFile;
   // ExposureTime: in µs

// Read camera exposure time directly from hardware
function EBSDGetExposureTime(CID:LongWord;out ExposureTime:integer):integer;stdcall external csAPILibFile;
   // ExposureTime: in µs

function EBSDGetImageConfiguration(CID:LongWord;out Width,Height:integer):integer;stdcall external csAPILibFile;
   //Width:  Current camera width
   //Height: Current camera height

// Set camera gain directly to hardware
function EBSDSetGain(CID:LongWord;Value:integer):integer;stdcall external csAPILibFile;

// Read camera gain directly from hardware
function EBSDGetGain(CID:LongWord;out Value:integer):integer;stdcall external csAPILibFile;

function EBSDGetTilt(CID:LongWord;out Value : double) : integer; stdcall external csAPILibFile;
function EBSDGetAvailablePatternFormatCount(CID:LongWord;out Count:integer):integer;stdcall external csAPILibFile;
   //Count : returns the amount of image format (binning)

function EBSDGetAvailablePatternFormat(CID:LongWord;const FormatIndex:integer;out Width,Height:integer):integer;stdcall external csAPILibFile;
   //FormatIndex: Seletion index of image format
   //Width:  Camera Width
   //Height: Camera Height

function EBSDSetPatternFormat(CID:LongWord;const FormatIndex:integer):integer;stdcall external csAPILibFile;
   //FormatIndex: The choosen Index for Camera Format

function EBSDSetPattern16bitMode(CID:LongWord;const Value:boolean):integer;stdcall external csAPILibFile;
   //Value: true (16bit Mode), false (8 bit Mode)

function EBSDGetEstimatedMappingTime(CID:LongWord;out Time:integer):integer;stdcall external csAPILibFile;

function EBSDStartAcquisitionFromPointList(CID: LongWord; aList : PPointArray; pointcount : LongInt) : LongInt; stdcall external csAPILibFile;
function EBSDGetPointResults(CID: LongWord; PointResults : PEBSDIndexingResultArray; var pointcount : LongInt) : LongInt; stdcall external csAPILibFile;

function ExternalSendMessageToCIDAndWait(CID:LongWord;str:PAnsiChar;Bufsize:DWORD):Integer;stdcall external csAPILibFile;

function HyMapGUILoadFromFile(CID:LongWord;aFilename:PAnsiChar;out Width,Height,DetCount,ImgCount:integer):LongInt;stdcall external csAPILibFile;
   // aFileName   : file name

function HyMapGUISaveToFile(CID:LongWord;aFilename:PAnsiChar):LongInt;stdcall external csAPILibFile;
   // aFileName   : file name

function FSDGetAutoScale(CID : LongWord; out Value : Boolean) : integer; stdcall external csAPILibFile;
function FSDSetAutoScale(CID : LongWord; Value : Boolean) : integer; stdcall external csAPILibFile;

implementation

end.
