/*
Bruker.API.Esprit.h
Header File for Bruker Esprit-Interface

Microsoft Visual Studio 2015
*/

#ifndef BRUKERAPIM4H
#define BRUKERAPIM4H

#include "Bruker.API.CommonFunctions.h"
#include <stddef.h>
#include <tchar.h>

// M4/M6 specific errors


const int IFC_ERROR_STAGE_NOT_INITIALIZED = -11;   // stage not initialized after power off

												   //--------------------------------------------------------------------------------------
												   // Stage functions
												   // for all parameters: X,Y,Z in mm
												   //                     Speed in mm/s
												   //                     Acc   in mm/s²
												   //--------------------------------------------------------------------------------------

												   // wait until stage stops automatically
const LPCTSTR
#ifdef _WIN64
csApiM4LibFile = _T("Bruker.API.M464.DLL");
#else
csApiM4LibFile = _T("Bruker.API.M4.DLL");
#endif

bool LoadM4API();

//----------------------------------------------------------------------------------
// Interface functions of Bruker.API.M4.DLL
//----------------------------------------------------------------------------------

__int32 WaitForStage(unsigned __int32 CID);

// move stage in x-y plane to a given position
// X,Y      : position values
// Speed    : speed to be used for movement
// Acc      : acceleration to be used for movement
// Wait     : wait until motor stops
__int32 MoveStageToXY(unsigned __int32 CID, double X, double Y, double Speed, double Acc, bool Wait);


// move stage in z direction to a given position
// Z        : position value
// Speed    : speed to be used for movement
// Acc      : acceleration to be used for movement
// Wait     : wait until motor stops
__int32 MoveStageToZ(unsigned __int32 CID, double Z, double Speed, double Acc, bool Wait);

// move stage in x-y-z, position and stop has to be controlled by caller
// XSpeed   : speed to be used for movement in X direction
// YSpeed   : speed to be used for movement in Y direction
// ZSpeed   : speed to be used for movement in Z direction
// XYAcc    : acceleration to be used for movement in x-y plane
// ZAcc     : acceleration to be used for movement in z direction
__int32 MoveStage(unsigned __int32 CID, double XSpeed, double YSpeed, double ZSpeed, double XYAcc, double ZAcc);


// check current stage position an stage state
// X,Y,Z    : position values
// Moving   : stage is moving or not
// State    : error flag, normally = 0, otherwise error
__int32 GetStagePositionAndState(unsigned __int32 CID, double& X, double& Y, double& Z, bool& Moving, int& State);

// stop stage immedialtely
__int32 StopStage(unsigned __int32 CID);

//--------------------------------------------------------------------------------------
// Camera functions
//--------------------------------------------------------------------------------------

// disable image acquisition from camera
__int32 DisableImageAcquisition(unsigned __int32 CID);

// enable image acquisition from camera
__int32 EnableImageAcquisition(unsigned __int32 CID);

// get camera count
__int32 GetCameraCount(unsigned __int32 CID, __int32& CameraCount);

// get camera image
__int32 GetCameraImage(unsigned __int32 CID, __int32 ImgWidth, bool HighQuality, __int32 CameraIndex, void* ImageBuffer, __int32& BufferSize);

// get camera configuration
__int32 GetCameraConfiguration(unsigned __int32 CID, __int32 CameraIndex, double& ExposureTime, double& Gamma, double& Gain);

// set camera configuration
__int32 SetCameraConfiguration(unsigned __int32 CID, __int32 CameraIndex, double ExposureTime, double Gamma, double Gain);

//get camera props
__int32 GetCameraProps(unsigned __int32 CID, __int32 CameraIndex, __int32& aWidth, __int32& aHeight, __int32& aPixelFormat);

//Autofocus
__int32 Autofocus(unsigned __int32 CID);

//--------------------------------------------------------------------------------------
// HyperMap start function (specific for M4/M6)
//--------------------------------------------------------------------------------------
// SPU            : Spectrometer to be used for mapping, normally '1'
// Left,Top,
// Right,Bottom   : Positions of map rectangle corners in mm
// PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
// PointTime      : acquisition time per point in ms 
__int32 HyMapStart(unsigned __int32 CID, __int32 SPU, double Left, double Top, double Right, double Bottom, unsigned __int32 PointCountX, double PointTime);

// HyperMap start function with Meander (specific for M4/M6)
// SPU            : Spectrometer to be used for mapping, normally '1'
// Left,Top,
// Right,Bottom   : Positions of map rectangle corners in mm
// PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
// PointTime      : acquisition time per point in ms 
// Meander		  : Meander 	
__int32 HyMapStartwMeander(unsigned __int32 CID, __int32 SPU, double Left, double Top, double Right, double Bottom, unsigned __int32 PointCountX, double PointTime, bool Meander);


#endif //  BrukerAPIM4H
