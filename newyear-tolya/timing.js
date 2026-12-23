// Times in seconds, matched to voice.mp3 (word at t in the file is heard at voice + t/rate).
// open: the box opens; the other names are scene starts.
var TIMING={dur:15,voice:.3,rate:1.06,box:0,open:.22,tree:1.8,w1:4.4,w2:5.8,w3:6.88,dream:8.35,home:10.05,end:12.55};
if(typeof module!='undefined')module.exports=TIMING;
