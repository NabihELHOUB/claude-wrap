// usage: cutout in.jpg out.png  — subject lift with Apple Vision (local, offline)
import Vision; import CoreImage; import AppKit
let a=CommandLine.arguments
let url=URL(fileURLWithPath:a[1])
guard let ci=CIImage(contentsOf:url) else{fatalError("read")}
let req=VNGenerateForegroundInstanceMaskRequest()
let h=VNImageRequestHandler(ciImage:ci)
try h.perform([req])
guard let r=req.results?.first else{fatalError("no subject")}
let buf=try r.generateMaskedImage(ofInstances:r.allInstances,from:h,croppedToInstancesExtent:true)
let out=CIImage(cvPixelBuffer:buf)
let ctx=CIContext()
try ctx.writePNGRepresentation(of:out,to:URL(fileURLWithPath:a[2]),format:.RGBA8,colorSpace:CGColorSpace(name:CGColorSpace.sRGB)!)
print("ok")
