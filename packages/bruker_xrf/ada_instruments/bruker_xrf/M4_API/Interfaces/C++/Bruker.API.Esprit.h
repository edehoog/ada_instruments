/*
Bruker.API.Esprit.h
Header File for Bruker Esprit-Interface 

Microsoft Visual Studio 2015
*/

#pragma once

#include <stddef.h>
#include <tchar.h>
#include "Bruker.API.CommonFunctions.h"
#include "Bruker.API.CommonStructures.h"

struct TFeatureData;
struct TRTEBSDCalibSettings;
struct TRTElementRegion;
struct TRTHyMapProfileSettings;
struct TRTImageInfoEx;
struct TSegment;

#pragma pack(push, 1)
struct TRTEBSDCalibSettings {
	__int32 TiltAngle;
	__int32 TiltAzimuthAngle;
	__int32 ScanRotation;
	__int32 WD;
	__int32 DetectorAxis;
	__int32 DetectorTilt;
	__int32 PhosphorSize;
};
#pragma pack(pop)

typedef TRTEBSDCalibSettings* PRTEBSDCalibSettings;

#pragma pack(push, 1)
struct TRTImageInfoEx {
	__int32 Magnification;
	double PixelSizeX;					// µm per Pixel
	double PixelSizeY;
	double HighVoltage;					// kV
	double WorkingDistance;				// mm
};
#pragma pack(pop)

typedef TRTImageInfoEx* PRTImageInfoEx;

#pragma pack(push, 1)					// describes 1 scan feature
struct TFeatureData {
	__int32 SegmentCount;
	PSegmentList Segments;
};
#pragma pack(pop)

typedef TFeatureData TFeatureDataList[1/*# range 0..0*/];
typedef TFeatureData* PFeatureDataList;

bool LoadEspritAPI();

//----------------------------------------------------------------------------------
// Interface functions of Bruker.API.Esprit.DLL
//----------------------------------------------------------------------------------

// Read current image device configuration
__int32 ImageGetConfiguration(unsigned __int32 CID, unsigned __int32& Width, unsigned __int32& Height, unsigned __int32& Average, bool& Ch1, bool& Ch2);

// Write current image device configuration
__int32 ImageSetConfiguration(unsigned __int32 CID, unsigned __int32 Width, unsigned __int32 Height, unsigned __int32 Average, bool Ch1, bool Ch2);

// Use external scan engine which triggers our scan generator trough an external signal
__int32 ImageSetExternalScan(unsigned __int32 CID, bool UseExternalScan);

// Aquire new image and read image data
__int32 ImageAquireImage(unsigned __int32 CID, __int32 Ch, bool ShowProgress, void* Buffer, __int32& BufSize, PRTImageInfoEx ImgInfo);

// Aquire new image and read image data
// Options  : Bit combination of the following values
//                cImgAcq_ShowProgress    = 1;
//                cImgAcq_UpdateSEMData   = 2;
__int32 ImageAquireImageEx(unsigned __int32 CID, __int32 Ch, void* Buffer, unsigned __int32 Options, __int32& BufSize, PRTImageInfoEx ImgInfo);

// Read the image field width from scan settings and SEM magnification, microns unit
__int32 ImageGetFieldWidth(unsigned __int32 CID, double& FieldWidth);

// Set drift correction vector
__int32 ImageSetExternalDriftCorrection(unsigned __int32 CID, double ShiftX, double ShiftY);

__int32 ImageGetDriftCorrectionActive(unsigned __int32 CID, bool& Active);

__int32 ImageGetLatestKnownScanPosition(unsigned __int32 CID, int& X, int& Y);

__int32 ImageGetScannedSegmentsCount(unsigned __int32 CID, __int64& aCount);

// Set electron beam position in image
__int32 ImageSetPoint(unsigned __int32 CID, unsigned __int32 X, unsigned __int32 Y);

// functions to deal with point lists
// CID           : connection identifier
// SPU           : spectrometer index (1..n)
// SegmentCount,
// LineSegments  : description of points to measure
// RealTime:     : acquisition time in ms
__int32 StartPointListMeasurement(unsigned __int32 CID, __int32 SPU, unsigned __int32 SegmentCount, PSegmentList LineSegments, unsigned __int32 RealTime);

//    CID         : connection identifier
//    Index       : spectrum index (1..n)
//    SpectrumBuf : buffer to hold complete spectrum with header (around 20kB), must be allocated by caller
//    BufSize     : size of spectrum buffer
__int32 GetPointListSpectrum(unsigned __int32 CID, __int32 Index, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);

__int32 QuantifyPointListSpectrum(unsigned __int32 CID, __int32 Index, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);

// CID        : connection identifier
// Index      : spectrum index (1..n)
// FileName   : filename to save to
__int32 SavePointListSpectrum(unsigned __int32 CID, __int32 Buffer, char* FileName);

///////////////////////////////////////////////////////////
// functions to deal with object lists                  ///
///////////////////////////////////////////////////////////
__int32 StartFeatureListMeasurement(unsigned __int32 CID, __int32 SPU, unsigned __int32 FeatureCount, PFeatureDataList Features, __int16** PixelTimes);

__int32 GetFeatureListSpectrum(unsigned __int32 CID, __int32 Index, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);

__int32 QuantifyFeatureListSpectrum(unsigned __int32 CID, __int32 Index, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);

__int32 SaveFeatureListSpectrum(unsigned __int32 CID, __int32 Buffer, char* FileName);

///////////////////////////////////////////////////////////
/// functions to communicate with SEM                   ///
///////////////////////////////////////////////////////////

__int32 SetSEMData(unsigned __int32 CID, double Magnification, double HighVoltage, double WorkingDistance);

__int32 GetSEMData(unsigned __int32 CID, double& Magnification, double& HighVoltage, double& WorkingDistance);

__int32 SetSEMParameter(unsigned __int32 CID, char* Params, char* ValueIDs, double* Values);

__int32 GetSEMParameter(unsigned __int32 CID, char* Params, char* ValueIDs, double* Values);

__int32 GetSEMBCData(unsigned __int32 CID, double& Brightness, double& Contrast);

__int32 SetSEMBCData(unsigned __int32 CID, double Brightness, double Contrast);

__int32 GetSEMProbeCurrent(unsigned __int32 CID, double& ProbeCurrent);

__int32 SetSEMProbeCurrent(unsigned __int32 CID, double ProbeCurrent);

__int32 GetSEMSpotSize(unsigned __int32 CID, double& SpotSize);

__int32 SetSEMSpotSize(unsigned __int32 CID, double SpotSize);

__int32 SetSEMDetector(unsigned __int32 CID, int Channel, char* DetectorName);

__int32 GetSEMDetector(unsigned __int32 CID, int Channel, char* DetectorName, __int32 BufSize);

__int32 SetSEMStageData(unsigned __int32 CID, double XPos, double YPos, double ZPos, double Tilt, double Rotation);

__int32 GetSEMStageData(unsigned __int32 CID, double& XPos, double& YPos, double& ZPos, double& Tilt, double& Rotation);

__int32 GetSEMStageRange(unsigned __int32 CID, double& Xmin, double& Xmax, double& Ymin, double& Ymax, double& Zmin, double& Zmax, double& Tmin, double& Tmax, double& Rmin, double& Rmax);

__int32 GetSEMStageState(unsigned __int32 CID, __int32& State);

__int32 GetSEMCapabilities(unsigned __int32 CID, char* Capabilities, __int32 BufSize);

__int32 GetSEMInfo(unsigned __int32 CID, char* Info, __int32 BufSize);

__int32 SetSEMExternalOn(unsigned __int32 CID);

__int32 SetSEMExternalOff(unsigned __int32 CID);

__int32 ResetSEMCommunication(unsigned __int32 CID);

__int32 SwitchSEMOff(unsigned __int32 CID, bool HVOff, bool BeamCurrentOff, bool BeamBlank);

///////////////////////////////////////////////////////////
/// Move EDS detector                                   ///
///////////////////////////////////////////////////////////

// Detector : Detector to be moved ( 1 in most cases )
// Position : Position to move to ( 1 = Park position, 2 = Acquisition position )
__int32 EDSSetDetectorPosition(unsigned __int32 CID, __int32 Detector, __int32 Position);

// Detector : Detector to ask for position ( 1 in most cases )
// Position : Current position ( 1 = Park position, 2 = Acquisition position )
__int32 EDSGetDetectorPosition(unsigned __int32 CID, __int32 Detector, __int32& Position);

///////////////////////////////////////////////////////////
/// Mapping functions                                   ///
///////////////////////////////////////////////////////////

// PixelTime   : Dwell time per Pixel in microseconds
// RealTime    : Acquisition time in s, RealTime=0 does exactly 1 scan
__int32 HyMapStart(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, unsigned __int32 RealTime);

// PixelTime   : Dwell time per Pixel in microseconds
// RealTime    : Acquisition time in s, RealTime=0 does exactly 1 scan
// Region      : Image region to be mapped   
__int32 HyMapStartEx(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, unsigned __int32 RealTime, const TFeatureData& Region);

// PixelTime   : Dwell time per Pixel in microseconds
// RealTime    : Acquisition time in s, RealTime=0 does exactly 1 scan
// Region      : Image region to be mapped
// Profile     : XML serialized profile
__int32 HyMapStartWithProfile(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, const TFeatureData& Region, char* Profile);

// MapSettings : Map settings
// Profile     : XML serialized profile
// BufSize     : Size of buffer
__int32 HyMapCreateProfile(const TRTHyMapProfileSettings& MapSettings, char* Profile, __int32& BufSize);

// DataFileName: complete name of existing mapping data file
// Profile     : XML serialized EDS map profile
__int32 SetDataAndProfileToUI(unsigned __int32 CID, char* DataFileName, char* Profile);


///////////////////////////////////////////////////////////
/// EBSD functions                                      ///
///////////////////////////////////////////////////////////

// Retrieve the list of predefined  acquisition setups
// Profiles    : buffer to store the list information
// BufSize    : Size of buffer
__int32 EBSDGetAcquisitionProfiles(unsigned __int32 CID, char* Profiles, __int32 BufSize);

// Load a predefined  acquisition setup
// Profile    : buffer with profile name to select
__int32 EBSDSelectAcquisitionProfile(unsigned __int32 CID, char* Profile);

// Start EBSD acquisition with selected setup
__int32 EBSDStartAcquisition(unsigned __int32 CID);

// Start EBSD acquisition with defined profile data
__int32 EBSDStartAcquisitionWithProfile(unsigned __int32 CID, char* Profile);

// Stop EBSD acquisition
__int32 EBSDStopAcquisition(unsigned __int32 CID);

// Retrieve EBSD acquisition state
// CurrentLine    : current acquisition Y -position
// PercentReady: Current state of Acquisition in %
// IndexingPercentReady : Current State of Indexing in %
// AcquisitionRunning : Is just giving the running state of the Acquisition
// IndexingRunning    : Is just giving the running state of the Indexing
__int32 EBSDGetAcquisitionState(unsigned __int32 CID, __int32& CurrentLine, __int32& PercentReady, __int32& IndexingPercentReady, bool& AcquisitionRunning, bool& IndexingRunning);

// Save EBSD acquisition data to file in Bruker format
// FileName    : File name for the file to store information (*.bcf)
// WithEdx     : Saves EDX Data
// WithPatterns: Saves Patterns
__int32 EBSDSaveToFile(unsigned __int32 CID, char* FileName, bool WithEdx, bool WithPatterns);

// BaseFileName: Base file name for the result files to export (map images…)
// ExportOptions: Integer representation of export options (Phase=2,IPFX=3,IPFY=4,IPFZ=5,Euler=6)
__int32 EBSDExportData(unsigned __int32 CID, char* BaseFileName, __int32 ExportOptions);

// Buffer:Pointer
// BufferSize:integer
// ExportOptions: longint representation of export options (Phase=2,IPFX=3,IPFY=4,IPFZ=5,Euler=6)
__int32 EBSDExportDataBuffer(unsigned __int32 CID, void* Buffer, int& BufferSize, int ExportOptions);

// BaseFileName: Base file name for the result list (ctf-file) to export
__int32 EBSDExportResults(unsigned __int32 CID, char* BaseFileName);

// Retrieve EBSD detector position
// Position : Detector position in mm
__int32 EBSDGetDetectorPosition(unsigned __int32 CID, double& Position);

// Move EBSD detector to specified position
// Position : Detector position in mm
// Speed    : Detector speed in mm/s:
__int32 EBSDSetDetectorPosition(unsigned __int32 CID, double Position, double Speed);

// Acquire pattern images, Buffer returns bitmap stream structure
__int32 EBSDImageAcquireEx(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY);

__int32 EBSDImageAcquireWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int NFrameAvg, double& PCX, double& PCY, double& PCL);


// Acquire pattern images, Buffer returns raw data
__int32 EBSDImageAcquireRawDataFromPosition(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int& Width, int& Height, int& PixelBytes);

__int32 EBSDImageAcquireRawDataFromPositionWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes);

// Acquire pattern images for multiple points, Buffer returns Bitmap image buffer

__int32 EBSDPointListImageAcquireWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, unsigned __int32 PointCount, PMultiPointList Points, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes);

// Acquire pattern images for multiple points, Buffer returns raw data buffer

__int32 EBSDPointListImageAcquireRawDataWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, unsigned __int32 PointCount, PMultiPointList Points, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes);


// Settings include:
// TiltAngle of the Detector
// TiltAzimuthAngle of the Detector;
// ScanRotation
// WD
// DetectorAxis
// DetectorTilt
// PhosphorSize
__int32 EBSDStartCalibration(unsigned __int32 CID, PRTEBSDCalibSettings Settings);

// Stop EBSD Calibration   
__int32  EBSDStopCalibration(unsigned __int32 CID);

//CurrentLine  : not yet in use
//PercentReady : Calibration state in %
//Running      : Running state of calibration
__int32 EBSDGetCalibrationState(unsigned __int32 CID, __int32& CurrentLine, __int32& PercentReady, bool& Running);

__int32 EBSDSaveEBSPImageFromPosition(unsigned __int32 CID, char* aBaseFilename, __int32 X, __int32 Y);

__int32 EBSDSetExposureTime(unsigned __int32 CID, __int32 ExposureTime);

__int32 EBSDGetExposureTime(unsigned __int32 CID, __int32& ExposureTime);

//Width:  Current camera width
//Height: Current camera height 
__int32 EBSDGetImageConfiguration(unsigned __int32 CID, __int32& Width, __int32& Height);

__int32 EBSDSetGain(unsigned __int32 CID, __int32 Value);

__int32 EBSDGetGain(unsigned __int32 CID, __int32& Value);

__int32 EBSDGetTilt(unsigned __int32 CID, double& Value);

//Count : returns the amount of image format (binning)
__int32 EBSDGetAvailablePatternFormatCount(unsigned __int32 CID, __int32& Count);

//FormatIndex: Seletion index of image format
//Width:  Camera Width
//Height: Camera Height
__int32 EBSDGetAvailablePatternFormat(unsigned __int32 CID, const __int32 FormatIndex, __int32& Width, __int32& Height);

//FormatIndex: The choosen Index for Camera Format 
__int32 EBSDSetPatternFormat(unsigned __int32 CID, const __int32 FormatIndex);

//Value: true (16bit Mode), false (8 bit Mode)
__int32 EBSDSetPattern16bitMode(unsigned __int32 CID, const bool Value);

__int32 EBSDGetEstimatedMappingTime(unsigned __int32 CID, __int32& Time);

//PointList: array of points to be measured
//PointCount: number of points to be measured
__int32 EBSDStartAcquisitionFromPointList(unsigned __int32 CID, PPointArray PointList, __int32 pointcount);

//PointResults: all results of the measured map
//pointcount: number of available results
//Call with PointResults == NULL and pointcount==0 to get number of results (for reserving sufficient space)
__int32 EBSDGetPointResults(unsigned __int32 CID, PEBSDIndexingResultArray PointResults, __int32 & pointcount);

