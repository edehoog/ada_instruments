unit Bruker.API.CommonFunctions_imp;

interface

uses  Types, Bruker.API.CommonTypes;

{$IFDEF ESPRIT}
   {$IFDEF AMAT}
      {$IFDEF WIN64}
		   const csAPILibFile = 'API.XMAI64.DLL';
      {$ELSE}
		   const csAPILibFile = 'API.XMAI.DLL';
      {$ENDIF}
   {$ELSE}
      {$IFDEF WIN64}
         const csAPILibFile = 'Bruker.API.Esprit64.DLL';
      {$ELSE}
         const csAPILibFile = 'Bruker.API.Esprit.DLL';
      {$ENDIF}
   {$ENDIF}
{$ELSE}
   {$IFDEF M4}
      {$IFDEF WIN64} 
			const csAPILibFile = 'Bruker.API.M464.DLL';
      {$ELSE}
			const csAPILibFile = 'Bruker.API.M4.DLL';
      {$ENDIF}
   {$ELSE}
      const csAPILibFile = 'Bruker.API.DLL';
   {$ENDIF}
{$ENDIF}

const      // Error constants generated from client program
   IFC_ERROR_IN_EXECUTION                 = -1;
   IFC_ERROR_WRONG_PARAMETER              = -2;
   IFC_ERROR_SPECTRUM_BUFFER_EMPTY        = -3;
   IFC_ERROR_PARAMETER_MISSED             = -4;
   IFC_ERROR_TOO_MANY_PARAMETERS          = -5;
   IFC_ERROR_USER_TERMINATED              = -6;
   IFC_ERROR_TIMEOUT                      = -7;
   IFC_ERROR_UNKNOWN_VALUE_NAME           = -8;
   IFC_ERROR_WRONG_VALUE_TYPE             = -9;
   IFC_ERROR_WRONG_LICENCE                = -10;
   IFC_ERROR_RESULT_BUFFER_INSUFFICIENT   = -11;
   IFC_ERROR_HARDWARE_LOCKED              = -12;
   IFC_ERROR_SEQUENCE                     = -13;

   IFC_WARNING_WRONG_ELEMENT              = 1;

   IFS_ERROR_PARAMETER_MISSED          = -51;   // returned by RTIFCServer.dll   24.2.2011 '11' -> '51'
   IFS_ERROR_FUNCTION_NOT_IMPLEMENTED  = -52;   // returned by RTIFCServer.dll   24.2.2011 '11' -> '52'
   IFS_ERROR_FUNTION_EXCEPTED          = -53;

   // Errors coming from OpenClient()
   CONN_ERROR_UNKNOWN                  = -21;
   CONN_ERROR_INTERFACE_NOT_CONNECTED  = -22;
   CONN_ERROR_PARAMETER_MISSED         = -23;
   CONN_ERROR_ANSWER_TIMEOUT           = -24;
   CONN_ERROR_SERVER_NOT_RESPONDING    = -25;
   CONN_ERROR_RESULT_MISSED            = -26;
   CONN_ERROR_NO_INTERFACE             = -27;
   CONN_ERROR_INVALID_LOGIN            = -28;
   CONN_ERROR_NO_CONNECTION_TO_SERVER  = -29;
   CONN_ERROR_SERVER                   = -30;
   CONN_ERROR_ACTION_ABORTED           = -31;

   // Error constants generated from Bruker.API.*.dll
   ERROR_WRONG_PARAMETER               = -101;
   ERROR_FILE_NOT_EXIST                = -102;
   ERROR_NO_CONNECTION                 = -103;
   ERROR_NO_ANSWER                     = -104;
   ERROR_CAN_NOT_START_PROCESS         = -105;
   ERROR_INVALID_RESULT_DATA           = -106;
   ERROR_SETTINGS_NOT_FOUND            = -107;
   ERROR_NO_SERVER_CONNECTION          = -108;  // no direct call to server possible (used in '..Direct' calls)
   ERROR_IN_EXECUTION                  = -109;
   ERROR_IFC_BUSY                      = -110;

   // State constants generated from Bruker.API.*.dll
   STATE_WAS_RUNNING_BEFORE            = -201;

//----------------------------------------------------------------------------------
// Interface functions of Bruker.API.*.DLL
//----------------------------------------------------------------------------------

// Set active language for interface, 'ge' for german, any other for english
function SetLanguage(Language:PAnsiChar):longint;stdcall;external csAPILibFile;

// Query all known servers for which can be used by client program
function QueryServers(pServerList:PAnsiChar;BufSize:longint):longint;stdcall;external csAPILibFile;

// Query all running client programs for connected servers
function QueryUser(pServer:PAnsiChar;pClientBuf:PAnsiChar;BufSize:longint):longint;stdcall;external csAPILibFile;

// Register a callback function with a predefined identifier
function RegisterAPICallback(CID:LongWord;ID:PAnsiChar;Callback:TAPICallback):integer;stdcall;external csAPILibFile;

// Start Quantax program and login automatically
function OpenClient(pServer,pUser,pPassword:PAnsiChar;StartNew,GUI:boolean;var CID:LongWord):longint;stdcall; external csAPILibFile;
   // Password    : Password of user with UserName
   // GUI         : Whether to start the user interface or not
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function OpenClientEx(pServer,pUser,pPassword:PAnsiChar;const Options:TOpenClientOptions;var CID:LongWord):longint;stdcall; external csAPILibFile;

function OpenClientTCP(pServer,pUser,pPassword,pHost:PAnsiChar;Port:word;const Options:TOpenClientOptions;var CID:LongWord):LongInt;stdcall; external csAPILibFile;

// query some information about a specific connection
function QueryInfo(CID:LongWord;pInfo:PAnsiChar;BufSize:longint):longint;stdcall;external csAPILibFile;

// query version information of connected application
function GetApplicationVersion(CID:LongWord;out Version,SubVersion,BugfixLevel,BuildNumber:longint):longint;stdcall;external csAPILibFile;

// Close corrent connection
function CloseConnection(CID:LongWord):longint;stdcall;external csAPILibFile;

// Stop Quantax
function CloseClient(CID:LongWord):longint;stdcall; external csAPILibFile;
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// returns description string for error values
function GetDebugErrorString(CID:LongWord;aError:Integer;pErrorStr:PAnsiChar;var BufSize:LongInt):LongInt;stdcall;external csAPILibFile;
// writes description string for error values to log
function WriteDebugErrorStringToLog(CID:LongWord;aError:Integer):LongInt;stdcall;external csAPILibFile;

// Is a specific client connection ok?
function CheckConnection(CID:LongWord):longint;stdcall;external csAPILibFile;


function CombineSpectrometer(CID:LongWord;Devices:longint):longint;stdcall; external csAPILibFile;
   // Devices     : bit combination of spectrometers to combine
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function GetSpectrometerStatus(CID:LongWord;SPU:longint;var Status:TRTSpectrometerStatus):integer; stdcall; external csAPILibFile;

function SetDetectorCoolingMode(CID:LongWord;SPU,Det,aCoolingMode:longint):integer; stdcall; external csAPILibFile;

function ResetSpectrometerInterlock(CID:LongWord;SPU:longint):integer;stdcall; external csAPILibFile;

function StartSpectrumMeasurement(CID:LongWord;Device:longint;RealTime:DWord):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // RealTime    : Measure time in ms ( 0 means endless measurement )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function StartSpectrumLifeTimeMeasurement(CID:LongWord;Device:longint;LifeTime:DWord):longint;stdcall;external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // LifeTime    : Life time in ms ( > 0 )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function StartSpectrumCounterMeasurement(CID:LongWord;SPU:longint;StartEnergy,EndEnergy:double;Counts:DWord):longint;stdcall;external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // StartEnergy,
   // EndEnergy   : Spectrum region borders for counter measurement (in keV)
   // Counts      : Counter value for automatic measurement stop
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function StopSpectrumMeasurement(CID:LongWord;Device:longint):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// Read some values about current aquisition
function GetSpectrumMeasureState(CID:LongWord;Device:longint;var Running:boolean;var State,PulseRate:double):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // Running     : Aquisition active or not
   // State       : State of aquisition in % ( 100 % means ready )
   // PulseRate
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function GetSpectrumMeasureStateEx(CID:LongWord;Device:longint;var Running:boolean;var State,PulseRate:double;var RealTime:longint):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // Running     : Aquisition active or not
   // State       : State of aquisition in % ( 100 % means ready )
   // PulseRate   : current input pulse rate in cps
   // RealTime    : current measure time in ms
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// Read current spectrum from spectrometer to buffer
function ReadSpectrum(CID:LongWord;Device:longint):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// Read current spectrometer configuration
function GetSpectrometerConfiguration(CID:LongWord;SPU:longint;var MaxEnergyIndex,PulseThroughputIndex:LongWord):longint;stdcall;external csAPILibFile;

// Read current spectrometer configuration for a given detector
function GetSpectrometerConfigurationEx(CID:LongWord;SPU,Det:longint;var MaxEnergyIndex,PulseThroughputIndex:LongWord):longint;stdcall;external csAPILibFile;

function SetSpectrometerConfiguration(CID:LongWord;SPU,Det:longint;const MaxEnergyIndex,PulseThroughputIndex:LongWord):longint;stdcall;external csAPILibFile;

function SetActiveDetectors(CID:LongWord;SPU:LongInt;const Detectors:DWord):LongInt;stdcall;external csAPILibFile;
   // Detectors : Active Detectors as bitmask (1 shl 0, etc.)

function GetActiveDetectors(CID:LongWord;SPU:LongInt;out Detectors:DWord):LongInt;stdcall;external csAPILibFile;
   // Detectors : Active Detectors as bitmask (1 shl 0, etc.)

function GetAvailableDetectors(CID:LongWord;SPU:LongInt;out Detectors:DWord):LongInt;stdcall;external csAPILibFile;
   // Detectors : Available Detectors as bitmask (1 shl 0, etc.)

function GetAvailableWDSDetectors(CID:LongWord;SPU:LongInt;out Detectors:DWord):LongInt;stdcall;external csAPILibFile;
   // Detectors : Available WDSDetectors as bitmask (1 shl 0, etc.)

function GetHardwareConfiguration(CID:LongWord;out aHardwareConfiguration:TRTHardwareConfiguration):LongInt;stdcall;external csAPILibFile;


function CalibrateSpectrometer(CID:LongWord;Device:longint;ShowProgress:boolean;Settings:PRTCalibSettings;Results:PRTCalibResults):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function GetSpectrometerParam(CID:LongWord;Device:longint;ParamName,ParamType:PAnsiChar;Buffer:pointer;BufSize:longint):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // ParamName   : Name of the parameter to read
   //               Current implemented names: 'MaxEnergy', 'PulseThroughput', 'DetectorTemperature' as 'longint' or 'Double'
   // ParamType   : Type of the parameter to read (Byte,Boolean,Word,longint,Double,Memory)
   // Buffer      : Pointer to variable of that type
   // BufSize     : if ParamType is Memory than BufSize if size of the memory block described by 'Buffer'
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function GetSpectrometerCount(CID:LongWord;out Value:integer):longint;stdcall;external csAPILibFile;
   // Reads the amount of available spectrometers

function GetSpectrometerRanges(CID:LongWord;SPU,Det:longint;out aDetectorSettings:TRTDetectorRanges):longint;stdcall;external csAPILibFile;
   // Gets SpectrometerRanges (Pulserate and EnergyRange)
   // MaxEnergy
   // PulseThroughPut
   // EnergyIndexCount
   // PulseIndexCount

// Read full parameter block of current spectrometer params (needed to create full Bruker spectrum)
function GetSpectrometerParams(CID:LongWord;SPU:longint;Buffer:pointer;var BufSize:longint):longint;stdcall; external csAPILibFile;


function GetSpectrum(CID:LongWord;Buffer:longint;pSpectrumBuf:PRTAPISpectrumHeaderRec;BufSize:longint):longint;stdcall; external csAPILibFile;
   // Buffer      : Buffer index ( 0 for loaded spectrum buffer, > 0 for spectrometer buffers )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

function QuantifySpectrum(CID:LongWord;Buffer:longint;pMethodName,pParams:PAnsiChar;pResultBuf:PAnsiChar;ResultBufSize:longint):longint;stdcall;external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// Sends a RCL 2.2 command to spectrometer and returns the answer( see RCL 2.2 description of commands )
function SendRCLCommand(CID:LongWord;Device:longint;pCommand,pAnswer:PAnsiChar;AnswerBufSize:longint):longint;stdcall; external csAPILibFile;
   // Device      : Number of spectrometer ( 1 in most cases )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// Sends a RCL 2.2 command to spectrometer, does not wait for answer ( see RCL 2.2 description of commands )
function SendRCLCommandOnly(CID:LongWord;Device:longint;Command:PAnsiChar):longint;stdcall; external csAPILibFile;

// Receives the answer of the above function
function ReceiveRCLAnswer(CID:LongWord;Device:longint;Answer:PAnsiChar;AnswerBufSize:longint):longint;stdcall; external csAPILibFile;

// Interupts QM100's communication to specified device until 'UnlockSpectrometer' is called
function LockSpectrometer(CID:LongWord;Device:longint):longint;stdcall; external csAPILibFile;
function UnlockSpectrometer(CID:LongWord;Device:longint):longint;stdcall; external csAPILibFile;

// Load spectrum from file to buffer
function LoadSpectrum(CID:LongWord;pFileName:PAnsiChar):longint;stdcall;external csAPILibFile;
   // pFilename   : Complete filename for spectrum ( normally with *.spx extension )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// Send spectrum back to 'loaded' buffer
function PutSpectrum(CID:LongWord;Spectrum:pointer;BufSize:longint):longint;stdcall;external csAPILibFile;
   // Spectrum    : Bruker spectrum buffer
   // BufferSize  : size of spectrum buffer
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )
   // Remarks     : if one wants to use that function one has to build a complete Bruker spectrum with
   //               functions 'GetSpectrum', 'GetSpectrometerParams' and 'CreateSpectrum'

// Save spectrum buffer to file
function SaveSpectrum(CID:LongWord;Buffer:longint;pFileName:PAnsiChar):longint;stdcall;external csAPILibFile;
   // pFilename   : Complete filename for spectrum ( normally with *.spx extension )
   // Result      : Function call sucessful or not ( 0 = success, otherwise error )

// Create a complete Bruker spectrum from spectrometer param block and channel data
function CreateSpectrum(SpectrometerParams:PAnsiChar;SpectrumData:PRTAPISpectrumHeaderRec;ResultData:PAnsiChar;var ResultSize:longint):longint;stdcall; external csAPILibFile;
function GetCorrectedSpectrum(SpectrometerParams:PAnsiChar;Spectrum:PRTAPISpectrumHeaderRec;ResultData:PDouble):longint;stdcall;external csAPILibFile;

function ShowSpectrum(CID:LongWord;Buffer:longint;Name:PAnsiChar):longint;stdcall;external csAPILibFile;
function DeleteSpectrum(CID:LongWord;aName:PAnsiChar):longint;stdcall;external csAPILibFile;

function GetSpectrumGraphic(CID:LongWord;Buffer:LongInt;Width,Height:LongInt;Format:PAnsiChar;ResultBuf:Pointer;var ResultBufSize:Cardinal):LongInt;stdcall;external csAPILibFile;
   // Buffer         : Buffer index ( 0 for loaded spectrum buffer, > 0 for spectrometer buffers )
   // Width,
   // Height         : Graphic dimension
   // Format         : bmp, png, jpeg, tif
   // ResultBuf      : should be able to save the whole image
   // ResultBufSize  : input is maximum, output is really used

// Get a list of avaliable hardware profiles from client
function GetHardwareProfiles(CID:LongWord;pProfiles:PAnsiChar;BufSize:longint):longint;stdcall;external csAPILibFile;
// Set a specific hardware profile
function SetHardwareProfile(CID:LongWord;pProfile:PAnsiChar):longint;stdcall;external csAPILibFile;
// Get a list of avaliable quantification methods
function GetQuantificationMethods(CID:LongWord;AutomaticOnly:boolean;pMethods:PAnsiChar;BufSize:longint):longint;stdcall;external csAPILibFile;
// Get a list of predefined elements from a given quant method
function GetQuantificationMethodElements(CID:LongWord;MethodName:PAnsiChar;ElementBuffer:PAnsiChar;BufSize:longint):longint;stdcall;external csAPILibFile;
// Call method editor for a given quant method
function EditQuantificationMethod(CID:LongWord;MethodName:PAnsiChar):longint;stdcall;external csAPILibFile;
function EditQuantificationMethodW(CID:LongWord;MethodName:PChar;Params:PAnsiChar):longint;stdcall;external csAPILibFile;
// Loads a method and saves it again. purpose: rename, conversion from mtd into mtdx
function CopyQuantificationMethod(CID:LongWord;MethodName,TargetName:pChar;ToProfile:boolean):integer;stdcall; external csAPILibFile;

// Get a channel region for desired element and X ray line
function GetRegionForElement(CID:LongWord;Buffer:longint;Params:PAnsiChar;ResultBuf:PAnsiChar;ResultBufSize:longint):longint;stdcall;external csAPILibFile;

// Xray tube functions
function XRayTubeSetConfiguration(CID:LongWord;Tube:longint;HighVoltage,Current,FilterIndex:DWord):longint;stdcall;external csAPILibFile;
   // HighVoltage : tube voltate [Volt]
   // Current     : tube current [µA]
   // FilterIndex : index of selected filter

function XRayTubeGetState(CID:LongWord;Tube:longint;out HighVoltage,Current,FilterIndex:DWord;out ShutterOpen:boolean):longint;stdcall;external csAPILibFile;
   // HighVoltage : tube voltate [Volt]
   // Current     : tube current [µA]
   // FilterIndex : index of selected filter

function XRayTubeOpenShutter(CID:LongWord;Tube:longint):longint;stdcall;external csAPILibFile;
function XRayTubeCloseShutter(CID:LongWord;Tube:longint):longint;stdcall;external csAPILibFile;
function XRayTubeHVOn(CID:LongWord;Tube:integer;DestHV,DestCurrent:integer;HVOn:boolean):longint;stdcall;external csAPILibFile;
function XRaySetActiveTube(CID:LongWord;Tube:integer):LongInt;stdcall;external csAPILibFile;
function XRayGetActiveTube(CID:LongWord;out Tube:integer):LongInt;stdcall;external csAPILibFile;

function SetImageExportParameter(CID:LongWord;ExportImageWidth:integer;ExportWithOverlay:boolean):LongInt;stdcall;external csAPILibFile;

// Hypermap functions, function 'HyMapStart' is specific for Esprit/M4
function HyMapStop(CID:LongWord;WaitForFrameEnd:boolean):longint;stdcall external csAPILibFile;

function HyMapClearDatabase(CID:LongWord):integer;stdcall external csAPILibFile;

function HyMapGetState(CID:LongWord;var Running:boolean;var MeasureState:double):longint;stdcall external csAPILibFile;
   // Running     : acquisition active or not
   // MeasureState: state of acquisition in %

function HyMapGetStateEx(CID:LongWord;var Running:boolean;var MeasureState:double;var CurrentLine:longint):longint;stdcall external csAPILibFile;
   // Running     : acquisition active or not
   // MeasureState: state of acquisition in %
   // CurrentLine : line which is currently scanned (0...map height-1)

function HyMapGetXYSpectrum(CID:LongWord;X,Y:longint;Corrected:boolean;SpectrumBuffer:PRTAPISpectrumHeaderRec;BufferSize:longint):longint;stdcall external csAPILibFile;
   // SpectrumBuffer : pointer to memory, must have space for one full spectrum

function HyMapGetLineSpectra(CID:LongWord;X,Y,Count:longint;Corrected:boolean;SpectrumBuffer:PPointerArray;BufferSize:longint):longint;stdcall external csAPILibFile;
   // SpectrumBuffer : pointer to array of pointers for spectra, must have space for 'Count' pointers, each with allocated space for a full spectrum

function HyMapGetLineSpectraDirect(CID:LongWord;X,Y,Count:longint;Corrected:boolean;SpectrumBuffer:PPointerArray;BufferSize:longint):longint;stdcall external csAPILibFile;
   // SpectrumBuffer : pointer to array of pointers for spectra, must have space for 'Count' pointers, each with allocated space for a full spectrum

function HyMapQuantifySpectra(CID:LongWord;Points:PPointArray;PointCount,Binning:longint;MethodName,Params:PAnsiChar;ResultBuf:PAnsiChar;ResultBufSize:longint):longint;stdcall external csAPILibFile;

function HyMapSaveToFile(CID:LongWord;aFileName:PAnsiChar):longint;stdcall external csAPILibFile;
   // aFileName   : file name
function HyMapLoadFromFile(CID:LongWord;aFileName:PAnsiChar; out Width,Height,DetCount,ImgCount:longint):longint;stdcall external csAPILibFile;
   // aFileName   : file name

function HyMapGetProcessingParamsGUI(CID:LongWord;Params:PAnsiChar;var BufferSize:LongWord):LongInt;stdcall external csAPILibFile;
   // BufferSize
   // Params : Processing Profile

implementation

end.
