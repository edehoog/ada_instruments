/*
Bruker.API.CommonTypes.h
Header File for Bruker Common-Interface

Microsoft Visual Studio 2015
*/

#ifndef BrukerAPICommonFunctionsH
#define BrukerAPICommonFunctionsH

#include <stddef.h>
#include <tchar.h>
#include <iostream>
#include <sstream>
#include <string>

struct TOpenClientOptions;
struct TRTAPISpectrumHeaderRec;
struct TRTCalibResults;
struct TRTCalibSettings;
struct TRTDetectorRanges;
struct TRTDetectorStatus;
struct TRTHardwareConfiguration;
struct TRTSpectrometerStatus;

#pragma pack(push, 1)					// structure to describe a point, should be compatible to Windows.Point
struct TPoint {
	int X;
	int Y;
};
#pragma pack(pop)


#pragma pack(push, 1)
struct TRTSpectrumHeaderRec {
	unsigned __int8 IdentifierLength;
	char Identifier[25];			// 'Rontec XRay spectrum'
	__int32 Version;				// Version information
	__int32 Size;					// Size in byte
	double DateTime;				// Delphi 5.0 version of date and time
	__int32 ChannelCount;			//
	__int32 ChannelOffset;			// First channel index
	double CalibrationAbs;			// Energy of first channel
	double CalibrationLin;          // keV per channel
	double SigmaAbs;				// Sigma^2 energy calibration
	double SigmaLin;
	// additional data compared to normal Roentec header
	__int32 RealTime;					// real measure time in ms
	__int32 LifeTime;					// life time in ms
};
#pragma pack(pop)


typedef TRTSpectrumHeaderRec* PRTSpectrumHeaderRec;

#pragma pack(push, 1)
struct TRTCalibSettings {
	__int32 Version;				// Version of record structure, should be '1' at the moment
	__int32 Element1;
	char* Line1;
	double Energy1;
	__int32 Element2;
	char* Line2;
	double Energy2;
	__int32 MaxTime;				// Maximum time to calibrate in ms, '0' indicates to use a internal statistics to decide to stop
#ifdef	BRUKERAPIESPRITH
	bool ShowProgress;				// Show progress information
#endif
};
#pragma pack(pop)

typedef TRTCalibSettings* PRTCalibSettings;

#pragma pack(push, 1)
struct TRTCalibResults {
	__int32 Version;
	double CalibLin, CalibAbs, FWHM, Fano;
};
#pragma pack(pop)


typedef TRTCalibResults* PRTCalibResults;

#pragma pack(push, 1)
struct TRTDetectorStatus {
	int Version;					// Version of structure, useful for later extensions
	int Status;						// -1=not present, 0=present but inactive, 1=active
	unsigned int CountRate;			// Current input count rate in cps
	int Temperature;				// Current temperature in °C
	unsigned int CoolingMode;		// Cooling mode (0=off, 1=on, 2=max. 3=heating, 4=unknown)
};
#pragma pack(pop)


#pragma pack(push, 1)
struct TRTSpectrometerStatus {
	int Version;					// Version of structure, useful for later extensions
	TRTDetectorStatus DetectorStatus[4/*# range 0..3*/];// Detector information
	unsigned int Status;			// 0=not detected, 1=standby, 2=interlock, 3=stopped, 4=running
	bool Ready;
};
#pragma pack(pop)


#pragma pack(push, 1)
struct TRTDetectorRanges {
	int MaxEnergy[8/*# range 0..7*/];
	int PulseThroughPut[8/*# range 0..7*/];
	int EnergyIndexCount;
	int PulseIndexCount;
};
#pragma pack(pop)


typedef TRTDetectorRanges* PRTDetectorRanges;

#pragma pack(push, 1)
struct TRTHardwareConfiguration {
	int Detector[4];				// [0..3] is SPU
	bool EBSD;
	bool Raster;
	int XrayTube;
};
#pragma pack(pop)


typedef TRTHardwareConfiguration* PRTHardwareConfiguration;


#pragma pack(push, 1)
struct TOpenClientOptions {
	int Version;
	int GUIMode;
	bool StartNew;
	unsigned __int8 IdentifierLength;
	char TCPHost[64];				// ab Version 2
	unsigned __int16 TCPPort;       // ab Version 2
};
#pragma pack(pop)

typedef TOpenClientOptions* POpenClientOptions;

enum TAPILogType {
	allError,
	allWarning,
	allInfo
};

// noch zu klären
// TAPILogTypes = set of TAPILogType;

typedef TPoint TPointArray[];
typedef TPointArray* PPointArray;

typedef void* TPointerArray[];
typedef void** PPointerArray;

// Error constants generated from client program

const int IFC_ERROR_IN_EXECUTION = -1;
const int IFC_ERROR_WRONG_PARAMETER = -2;
const int IFC_ERROR_SPECTRUM_BUFFER_EMPTY = -3;
const int IFC_ERROR_PARAMETER_MISSED = -4;
const int IFC_ERROR_TOO_MANY_PARAMETERS = -5;
const int IFC_ERROR_USER_TERMINATED = -6;
const int IFC_ERROR_TIMEOUT = -7;
const int IFC_ERROR_UNKNOWN_VALUE_NAME = -8;
const int IFC_ERROR_WRONG_VALUE_TYPE = -9;
const int IFC_ERROR_WRONG_LICENCE = -10;
const int IFC_ERROR_RESULT_BUFFER_INSUFFICIENT = -11;
const int IFC_ERROR_HARDWARE_LOCKED = -12;
const int IFC_ERROR_SEQUENCE = -13;
const int IFC_WARNING_WRONG_ELEMENT = 1;
const int IFS_ERROR_PARAMETER_MISSED = -51;				// returned by RTIFCServer.dll   24.2.2011 '11' -> '51'
const int IFS_ERROR_FUNCTION_NOT_IMPLEMENTED = -52;		// returned by RTIFCServer.dll   24.2.2011 '11' -> '52'
const int IFS_ERROR_FUNTION_EXCEPTED = -53;

// Errors coming from OpenClient()
const __int32 CONN_ERROR_UNKNOWN = -21;
const __int32 CONN_ERROR_INTERFACE_NOT_CONNECTED = -22;
const __int32 CONN_ERROR_PARAMETER_MISSED = -23;
const __int32 CONN_ERROR_ANSWER_TIMEOUT = -24;
const __int32 CONN_ERROR_SERVER_NOT_RESPONDING = -25;
const __int32 CONN_ERROR_RESULT_MISSED = -26;
const __int32 CONN_ERROR_NO_INTERFACE = -27;
const __int32 CONN_ERROR_INVALID_LOGIN = -28;
const __int32 CONN_ERROR_NO_CONNECTION_TO_SERVER = -29;
const __int32 CONN_ERROR_SERVER = -30;
const __int32 CONN_ERROR_ACTION_ABORTED = -31;

// Error constants generated from Bruker.API.*.dll
const int ERROR_WRONG_PARAMETER = -101;
const int ERROR_FILE_NOT_EXIST = -102;
const int ERROR_NO_CONNECTION = -103;
const int ERROR_NO_ANSWER = -104;
const int ERROR_CAN_NOT_START_PROCESS = -105;
const int ERROR_INVALID_RESULT_DATA = -106;
const int ERROR_SETTINGS_NOT_FOUND = -107;
const int ERROR_NO_SERVER_CONNECTION = -108;  // no direct call to server possible (used in '..Direct' calls
const int ERROR_IN_EXECUTION = -109;
const int ERROR_IFC_BUSY = -110;

// State constants generated from Bruker.API.*.dll
const int STATE_WAS_RUNNING_BEFORE = -201;

bool LoadCommonFunctions(const wchar_t* LibFile);

// Convert Int to String
std::string IntToString(int number);

// Convert Double to String
std::string DoubleToString(double number);

//----------------------------------------------------------------------------------
// Interface functions of Bruker.API.*.DLL
//----------------------------------------------------------------------------------

// Set active language for interface, 'ge' for german, any other for english
__int32  SetLanguage(char* Language);

// Query all known servers for which can be used by client program
__int32 QueryServers(char* pServerList, __int32 BufSize);

// Query all running client programs for connected servers
__int32 QueryUser(char* pServer, char* pClientBuf, __int32 BufSize);

// Start Quantax program and login automatically
// Password   : Password of user with UserName
// GUI        : Whether to start the user interface or not
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 OpenClient(char* pServer, char* pUser, char* pPassword, bool StartNew, bool GUI, unsigned __int32& CID);

__int32 OpenClientEx(char* pServer, char* pUser, char* pPassword, const TOpenClientOptions& Options, unsigned __int32& CID);

__int32 OpenClientTCP(char* pServer, char* pUser, char* pPassword, char* pHost, unsigned __int16 Port, const TOpenClientOptions Options, unsigned __int32& CID);

// query some information about a specific connection
__int32 QueryInfo(unsigned __int32 CID, char* pInfo, __int32 BufSize);

// Close corrent connection

__int32 CloseConnection(unsigned __int32 CID);

// Stop Quantax   
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 CloseClient(unsigned __int32 CID);

// returns description string for error values
__int32 GetDebugErrorString(unsigned int CID, int aError, char* pErrorStr, int& BufSize);

// writes description string for error values to log
__int32 WriteDebugErrorStringToLog(unsigned int CID, int aError);

// Is a specific client connection ok?
__int32  CheckConnection(unsigned __int32 CID);

// Devices    : bit combination of spectrometers to combine
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 CombineSpectrometer(unsigned __int32 CID, __int32 Devices);

__int32 GetSpectrometerStatus(unsigned int CID, int SPU, TRTSpectrometerStatus& Status);

__int32 SetDetectorCoolingMode(unsigned int CID, int SPU, int Det, int aCoolingMode);

__int32 ResetSpectrometerInterlock(unsigned int CID, int SPU);

// Device    : Number of spectrometer ( 1 in most cases )
// RealTime : Measure time in ms ( 0 means endless measurement )
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 StartSpectrumMeasurement(unsigned __int32 CID, __int32 Device, unsigned __int32 RealTime);

// Device   : Number of spectrometer ( 1 in most cases )
// LifeTime : Life time in ms ( > 0 )
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 StartSpectrumLifeTimeMeasurement(unsigned __int32 CID, __int32 Device, unsigned __int32 LifeTime);

// Device       : Number of spectrometer ( 1 in most cases )
// StartEnergy,
// EndEnergy   : Spectrum region borders for counter measurement (in keV)
// Counts      : Counter value for automatic measurement stop 
// Result        : Function call sucessful or not ( 0 = success, otherwise error )
__int32 StartSpectrumCounterMeasurement(unsigned __int32 CID, __int32 SPU, double StartEnergy, double EndEnergy, unsigned __int32 Counts);

// Device        : Number of spectrometer ( 1 in most cases )
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 StopSpectrumMeasurement(unsigned __int32 CID, __int32 Device);

// Read some values about current aquisition
// Device    : Number of spectrometer ( 1 in most cases )
// Running    : Aquisition active or not
// State        : State of aquisition in % ( 100 % means ready )
// PulseRate
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrumMeasureState(unsigned __int32 CID, __int32 Device, bool& Running, double& State, double& PulseRate);

// Device    : Number of spectrometer ( 1 in most cases )
// Running    : Aquisition active or not
// State        : State of aquisition in % ( 100 % means ready )
// PulseRate: current input pulse rate in cps
// RealTime : current measure time in ms
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrumMeasureStateEx(unsigned __int32 CID, __int32 Device, bool& Running, double& State, double& PulseRate, __int32& RealTime);

// Read current spectrum from spectrometer to buffer
// Device     : Number of spectrometer ( 1 in most cases )
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 ReadSpectrum(unsigned __int32 CID, __int32 Device);

// Read current spectrometer configuration
__int32 GetSpectrometerConfiguration(unsigned __int32 CID, __int32 SPU, unsigned __int32& MaxEnergy, unsigned __int32& PulseThroughput);

// Read current spectrometer configuration for a given detector
__int32 GetSpectrometerConfigurationEx(unsigned int CID, int SPU, int Det, unsigned int& MaxEnergyIndex, unsigned int& PulseThroughputIndex);

__int32 SetSpectrometerConfiguration(unsigned int CID, int SPU, int Det, const unsigned int MaxEnergyIndex, const unsigned int PulseThroughputIndex);

// Detectors : Active Detectors as bitmask (1 shl 0, etc.)
__int32 SetActiveDetectors(unsigned int CID, int SPU, const unsigned int Detectors);

// Detectors : Active Detectors as bitmask (1 shl 0, etc.)
__int32 GetActiveDetectors(unsigned int CID, int SPU, unsigned int& Detectors);

// Detectors : Available Detectors as bitmask (1 shl 0, etc.)
__int32 GetAvailableDetectors(unsigned int CID, int SPU, unsigned int& Detectors);

// Detectors : Available WDSDetectors as bitmask (1 shl 0, etc.)
__int32 GetAvailableWDSDetectors(unsigned int CID, int SPU, unsigned int& Detectors);

__int32 GetHardwareConfiguration(unsigned int CID, TRTHardwareConfiguration& aHardwareConfiguration);

// Device      : Number of spectrometer ( 1 in most cases )
// Result      : Function call sucessful or not ( 0 = success, otherwise error )
__int32 CalibrateSpectrometer(unsigned __int32 CID, __int32 Device, bool ShowProgress, PRTCalibSettings Settings, PRTCalibResults Results);

// Device     : Number of spectrometer ( 1 in most cases )
// ParamName: Name of the parameter to read
//                 Current implemented names: 'MaxEnergy', 'PulseThroughput', 'DetectorTemperature' as 'Integer' or 'Double'
// ParamType: Type of the parameter to read (Byte,Boolean,Word,Integer,Double,Memory)
// Buffer     : Pointer to variable of that type
// BufSize    : if ParamType is Memory than BufSize if size of the memory block described by 'Buffer'
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrometerParam(unsigned __int32 CID, __int32 Device, char* ParamName, char* ParamType, void* Buffer, __int32 BufSize);

// Reads the amount of available spectrometers
__int32 GetSpectrometerCount(unsigned int CID, int& Value);

// Gets SpectrometerRanges (Pulserate and EnergyRange)
// MaxEnergy
// PulseThroughPut
// EnergyIndexCount
// PulseIndexCount
__int32 GetSpectrometerRanges(unsigned int CID, int SPU, int Det, TRTDetectorRanges& aDetectorSettings);

// Read full parameter block of current spectrometer params (needed to create full Bruker spectrum)
__int32 GetSpectrometerParams(unsigned __int32 CID, __int32 SPU, void* Buffer, __int32& BufSize);

// Buffer     : Buffer index ( 0 for loaded spectrum buffer, > 0 for spectrometer buffers )
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrum(unsigned __int32 CID, __int32 Buffer, PRTSpectrumHeaderRec pSpectrumBuf, __int32 BufSize);

// Device    : Number of spectrometer ( 1 in most cases )
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 QuantifySpectrum(unsigned __int32 CID, __int32 Buffer, char* pMethodName, char* pParams, char* pResultBuf, __int32 ResultBufSize);


// Sends a RCL 2.2 command to spectrometer and returns the answer( see RCL 2.2 description of commands )
// Device    : Number of spectrometer ( 1 in most cases )
// Result     : Function call sucessful or not ( 0 = success, otherwise error )
__int32 SendRCLCommand(unsigned __int32 CID, __int32 Device, char* pCommand, char* pAnswer, __int32 AnswerBufSize);

// Sends a RCL 2.2 command to spectrometer, does not wait for answer ( see RCL 2.2 description of commands )
__int32 SendRCLCommandOnly(unsigned __int32 CID, __int32 Device, char* Command);

// Receives the answer of the above function
__int32 ReceiveRCLAnswer(unsigned __int32 CID, __int32 Device, char* Answer, __int32 AnswerBufSize);

// Interupts QM100's communication to specified device until 'UnlockSpectrometer' is called
__int32 LockSpectrometer(unsigned __int32 CID, __int32 Device);

__int32 UnlockSpectrometer(unsigned __int32 CID, __int32 Device);

// Load spectrum from file to buffer
// pFilename   : Complete filename for spectrum ( normally with *.spx extension )
// Result        : Function call sucessful or not ( 0 = success, otherwise error )
__int32 LoadSpectrum(unsigned __int32 CID, char* pFileName);

// Send spectrum back to 'loaded' buffer
// Spectrum    : Bruker spectrum buffer
// BufferSize  : size of spectrum buffer
// Result      : Function call sucessful or not ( 0 = success, otherwise error )
// Remarks     : if one wants to use that function one has to build a complete Bruker spectrum with
//               functions 'GetSpectrum', 'GetSpectrometerParams' and 'CreateSpectrum'
__int32 PutSpectrum(unsigned __int32 CID, void* Spectrum, __int32 BufSize);

// Save spectrum buffer to file
// pFilename   : Complete filename for spectrum ( normally with *.spx extension )
// Result      : Function call sucessful or not ( 0 = success, otherwise error )
__int32 SaveSpectrum(unsigned __int32 CID, __int32 Buffer, char* pFileName);

// Create a complete Bruker spectrum from
__int32 CreateSpectrum(char* SpectrometerParams, PRTSpectrumHeaderRec SpectrumData, char* ResultData, __int32& ResultSize);

__int32 GetCorrectedSpectrum(char* SpectrometerParams, PRTSpectrumHeaderRec Spectrum, double* ResultData);

__int32 ShowSpectrum(unsigned __int32 CID, __int32 Buffer, char* Name);

__int32 DeleteSpectrum(unsigned __int32 CID, char* aName);

// Buffer         : Buffer index ( 0 for loaded spectrum buffer, > 0 for spectrometer buffers )
// Width,
// Height         : Graphic dimension
// Format         : bmp, png, jpeg, tif
// ResultBuf      : should be able to save the whole image
// ResultBufSize  : input is maximum, output is really used
__int32 GetSpectrumGraphic(unsigned __int32 CID, int Buffer, int Width, int Height, char* Format, void* ResultBuf, unsigned int& ResultBufSize);


// Get a list of avaliable hardware profiles from client
__int32 GetHardwareProfiles(unsigned __int32 CID, char* pProfiles, __int32 BufSize);

// Set a specific hardware profile
__int32 SetHardwareProfile(unsigned __int32 CID, char* pProfile);

// Get a list of avaliable quantification methods
__int32 GetQuantificationMethods(unsigned __int32 CID, bool AutomaticOnly, char* pMethods, __int32 BufSize);

// Get a list of predefined elements from a given quant method
__int32 GetQuantificationMethodElements(unsigned __int32 CID, char* MethodName, char* ElementBuffer, __int32 BufSize);

// Call method editor for a given quant method
__int32 EditQuantificationMethod(unsigned __int32 CID, char* MethodName);

// Loads a method and saves it again. purpose: rename, conversion from mtd into mtdx
__int32 CopyQuantificationMethod(unsigned int CID, char* MethodName, char* TargetName, bool ToProfile);

// Get a channel region for desired element and X ray line
__int32 GetRegionForElement(unsigned __int32 CID, __int32 Buffer, char* Params, char* ResultBuf, __int32 ResultBufSize);

// Xray tube functions

// HighVoltage : tube voltate [Volt]
// Current     : tube current [µA]
// FilterIndex : index of selected filter
__int32 XRayTubeSetConfiguration(unsigned int CID, int Tube, unsigned int HighVoltage, unsigned int Current, unsigned int FilterIndex);

// HighVoltage : tube voltate [Volt]
// Current     : tube current [µA]
// FilterIndex : index of selected filter
__int32 XRayTubeGetState(unsigned int CID, int Tube, unsigned int& HighVoltage, unsigned int& Current, unsigned int& FilterIndex, bool& ShutterOpen);

__int32 XRayTubeOpenShutter(unsigned int CID, int Tube);

__int32 XRayTubeCloseShutter(unsigned int CID, int Tube);

__int32 XRayTubeHVOn(unsigned int CID, int Tube, int DestHV, int DestCurrent, bool HVOn);

__int32 XRaySetActiveTube(unsigned int CID, int Tube);

__int32 XRayGetActiveTube(unsigned int CID, int& Tube);

__int32 SetImageExportParameter(unsigned int CID, int ExportImageWidth, bool ExportWithOverlay);

// Hypermap functions, function 'HyMapStart' is specific for Esprit/M4

__int32 HyMapStop(unsigned __int32 CID, bool WaitForFrameEnd);

__int32 HyMapClearDatabase(unsigned int CID);

// Running     : acquisition active or not
// MeasureState: state of acquisition in %
__int32 HyMapGetState(unsigned __int32 CID, bool& Running, double& MeasureState);

// Running     : acquisition active or not
// MeasureState: state of acquisition in %
// CurrentLine : line which is currently scanned (0...map height-1)
__int32 HyMapGetStateEx(unsigned __int32 CID, bool& Running, double& MeasureState, __int32& CurrentLine);

// SpectrumBuffer : pointer to memory, must have space for one full spectrum
__int32 HyMapGetXYSpectrum(unsigned __int32 CID, __int32 X, __int32 Y, bool Corrected, PRTSpectrumHeaderRec SpectrumBuffer, __int32 BufferSize);

// SpectrumBuffer : pointer to array of pointers for spectra, must have space for 'Count' pointers, each with allocated space for a full spectrum
__int32 HyMapGetLineSpectra(unsigned __int32 CID, __int32 X, __int32 Y, __int32 Count, bool Corrected, PPointerArray SpectrumBuffer, __int32& BufferSize);

__int32 HyMapQuantifySpectra(unsigned __int32 CID, PPointArray Points, __int32 PointCount, __int32 Binning, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize);

// aFileName   : file name
__int32 HyMapSaveToFile(unsigned __int32 CID, char* aFileName);

// aFileName   : file name
__int32 HyMapLoadFromFile(unsigned _int32 CID, char* aFileName, int& Width, int& Height, int& DetCount, int& ImgCount);

// SpectrumBuffer : pointer to memory, must have space for one full spectrum
// BufferSize     : size of the above buffer
__int32 HyMapGetMaxPixelSpectrum(unsigned int CID, PRTSpectrumHeaderRec SpectrumBuffer, int BufferSize);

#ifdef	BRUKERAPIESPRITH
__int32 HyMapQuantifyMaxPixelSpectrum(unsigned int CID, char* MethodName, char* Params, char* ResultBuf, int ResultBufSize);
#endif

// pMethodName    : name of method to be used
// pElementBuffer : buffer to get a list of atomic numbers as result of element identification
// ElementBufSize : size of element buffer
__int32 HyMapAutoIdent(unsigned int CID, char* pMethodName, char* pElementBuffer, int ElementBufSize);

// Format       : bmp, png, jpeg, tif
// ImgChannel   : the plane to be shown
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetImage(unsigned int CID, char* Format, int ImgChannel, void* Buffer, unsigned int& BufferSize);

// ElementIndex : the plane to be shown
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetElementData(unsigned int CID, int ElementIndex, void* Buffer, unsigned int& BufferSize);

// Format       : bmp, png, jpeg, tif
// ElementIndex : the plane to be shown
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetElementImage(unsigned int CID, char* Format, int ElementIndex, void* Buffer, unsigned int& BufferSize);

// Format       : bmp, png, jpeg, tif
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetMixedMapImage(unsigned int CID, char* Format, void* Buffer, unsigned int& BufferSize);

// ImgChannel   : the plane to be shown
// aFileName   : file name
__int32 HyMapSaveImage(unsigned int CID, int ImgChannel, char* aFileName);

// ElementIndex : the plane to be shown
// aFileName   : file name
__int32 HyMapSaveElementImage(unsigned int CID, int ElementIndex, char* aFileName);

// aFileName   : file name
__int32 HyMapSaveMixedMapImage(unsigned int CID, char* aFileName);


#endif //  BrukerAPICommonFunctionsH