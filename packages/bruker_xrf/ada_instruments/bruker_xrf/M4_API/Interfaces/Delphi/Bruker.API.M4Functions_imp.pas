unit Bruker.API.M4Functions_imp;

interface

uses  Types, Bruker.API.CommonFunctions_imp;

const
   // M4/M6 specific errors
   IFC_ERROR_STAGE_NOT_INITIALIZED  = -11;   // stage not initialized after power off

//--------------------------------------------------------------------------------------
// Stage functions
// for all parameters: X,Y,Z in mm
//                     Speed in mm/s
//                     Acc   in mm/s²
//--------------------------------------------------------------------------------------

// wait until stage stops automatically
function WaitForStage(CID:LongWord):longint;stdcall;external csAPILibFile;

// move stage in x-y plane to a given position
function MoveStageToXY(CID:LongWord;X,Y,Speed,Acc:double;Wait:boolean):longint;stdcall;external csAPILibFile;
   // X,Y      : position values
   // Speed    : speed to be used for movement
   // Acc      : acceleration to be used for movement
   // Wait     : wait until motor stops
   
// move stage in z direction to a given position
function MoveStageToZ(CID:LongWord;Z,Speed,Acc:double;Wait:boolean):longint;stdcall;external csAPILibFile;
   // Z        : position value
   // Speed    : speed to be used for movement
   // Acc      : acceleration to be used for movement
   // Wait     : wait until motor stops

// move stage in x-y-z, position and stop has to be controlled by caller
function MoveStage(CID:LongWord;XSpeed,YSpeed,ZSpeed,XYAcc,ZAcc:double):longint;stdcall;external csAPILibFile;
   // XSpeed   : speed to be used for movement in X direction
   // YSpeed   : speed to be used for movement in Y direction
   // ZSpeed   : speed to be used for movement in Z direction
   // XYAcc    : acceleration to be used for movement in x-y plane
   // ZAcc     : acceleration to be used for movement in z direction
   
// check current stage position an stage state
function GetStagePositionAndState(CID:LongWord;out X,Y,Z:double;out Moving:boolean;out State:longint):longint;stdcall;external csAPILibFile;
   // X,Y,Z    : position values
   // Moving   : stage is moving or not
   // State    : error flag, normally = 0, otherwise error
   
// stop stage immedialtely
function StopStage(CID:LongWord):longint;stdcall;external csAPILibFile;

//--------------------------------------------------------------------------------------
// Camera functions
//--------------------------------------------------------------------------------------

// disable image acquisition from camera
function DisableImageAcquisition(CID:LongWord):longint;stdcall;external csAPILibFile;
// enable image acquisition from camera
function EnableImageAcquisition(CID:LongWord):longint;stdcall;external csAPILibFile;
// get camera count
function GetCameraCount(CID:LongWord;out CameraCount:integer):integer;stdcall;external csAPILibFile;
// get camera image
function GetCameraImage(CID:LongWord;ImgWidth:integer;HighQuality:boolean;CameraIndex:integer;ImageBuffer:Pointer;var BufferSize:integer):integer;stdcall;external csAPILibFile;
// get camera configuration
function GetCameraConfiguration(CID:LongWord;CameraIndex:integer;out ExposureTime,Gamma, Gain:double):integer;stdcall;external csAPILibFile;
// set camera configuration
function SetCameraConfiguration(CID:LongWord;CameraIndex:integer;ExposureTime,Gamma, Gain:double):integer;stdcall;external csAPILibFile;
// get camera properties
//function GetCameraProperties(CID:LongWord;CameraIndex:integer;out Width,Height,PixelFormat:integer):integer;stdcall;external csAPILibFile;
//get camera props
function GetCameraProps(CID:LongWord;CameraIndex:integer;out aWidth,aHeight,aPixelFormat:integer):integer;stdcall;external csAPILibFile;
//Autofocus
function Autofocus(CID:LongWord):integer;stdcall;external csAPILibFile;

//--------------------------------------------------------------------------------------
// HyperMap start function (specific for M4/M6)
//--------------------------------------------------------------------------------------

function HyMapStart(CID:LongWord;SPU:longint;Left,Top,Right,Bottom:double;PointCountX:DWord;PointTime:double):longint;stdcall;external csAPILibFile;
   // SPU            : Spectrometer to be used for mapping, normally '1'
   // Left,Top,
   // Right,Bottom   : Positions of map rectangle corners in mm
   // PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
   // PointTime      : acquisition time per point in ms 
   
function HyMapStartwMeander(CID:LongWord;SPU:longint;Left,Top,Right,Bottom:double;PointCountX:DWord;PointTime:double;Meander:boolean):longint;stdcall;external csAPILibFile;
   // SPU            : Spectrometer to be used for mapping, normally '1'
   // Left,Top,
   // Right,Bottom   : Positions of map rectangle corners in mm
   // PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
   // PointTime      : acquisition time per point in ms 
   // Meander		 : Meander switch	

implementation

end.
