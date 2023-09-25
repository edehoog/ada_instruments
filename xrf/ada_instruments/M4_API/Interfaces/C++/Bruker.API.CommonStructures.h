/*
Bruker.API.Common-Structures.h
Header File for common used structures (esprit and dataimport)

Microsoft Visual Studio 2015
*/


#ifndef BRUKERAPICOMMONSTRUCTURESH
#define BRUKERAPICOMMONSTRUCTURESH


#pragma pack(push, 1)
struct TMultiPoints {
	unsigned __int32 X;
	unsigned __int32 Y;
};
#pragma pack(pop)

// typedef TSegment TSegmentList[8192/*# range 0..8191*/];
typedef TMultiPoints TMultiPointList[65536];
typedef TMultiPoints* PMultiPointList;


#pragma pack(push, 1)
struct TSegment {
	unsigned __int32 Y;
	unsigned __int32 XStart;
	__int32 XCount;
};
#pragma pack(pop)


// typedef TSegment TSegmentList[8192/*# range 0..8191*/];
typedef TSegment TSegmentList[65536];
typedef TSegment* PSegmentList;

#pragma pack(push, 1)
struct TRTElementRegion {
	__int32 Element;
	unsigned __int8 IdentifierLength;
	char Line[10];					// can be ‘K’, ‘KA’, ‘LA’ ….
	double Energy;					// set element=0 if you want to use a specific energy, if you use element and line it can be ‘0’
	double Width;					// this is factor to enlarge/shrink the region
	unsigned char R, G, B;			//
};
#pragma pack(pop)


#pragma pack(push, 1)
struct TRTHyMapProfileSettings {
	__int32 Version;				// Version of structure, useful for later extensions, =1 at the moment
									//Element settings
	__int32 ElementCount;
	TRTElementRegion ElementRegions[51/*# range 0..50*/];
	// Map-Options
	__int32 ImageFilter;			// 0=none, 1=smooth, 2=sharpen
	__int32 MapFilter;				// 0=none, 1=average, 2=smooth, 3=automatic
	__int32 MapFilterWidth;			// filter with in pixel 3…19
	__int32 ColorMixMethod;			// 0=standard, 1=enhanced
	double Brightness;				// -1..1
	double Gamma;					// 0..2
	double ColorSaturation;			// 0..2, default should be ‘1’
	bool AbsoluteScaling;
	bool Normalization;
	bool Deconvolution;
};
#pragma pack(pop)

//typedef TPoint * PPointArray;

#pragma pack(push, 1)
struct TEBSDIndexingResult {
      __int32 MapX, MapY;
      __int32 RadonBandCount;
      __int32 nIndexedBands ;
      __int32 phase;
      double phi1;
      double phi;
      double phi2;
      double RadonQuality;
      double MAD;
};
#pragma pack(pop)
typedef TEBSDIndexingResult * PEBSDIndexingResultArray;


#endif // BRUKERAPICOMMONSTRUCTURESH