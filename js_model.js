function jsModel(A,D,N,h,m){
  const M=1n<<BigInt(m),W=(A+(M-1n-D)+1n)%M,cout=(A+(M-1n-D)+1n)>=M?1:0,G=W>=N?1:0,s=m/4;
  const slices=[];
  for(let k=0;k<s;k++){
    const shift=BigInt(4*k),mask=15n;
    const w=(W>>shift)&mask, n=(N>>shift)&mask;
    slices.push([w===n?1:0, w>n?1:0]);
  }
  return{W:W.toString(),cout,G,wajib:cout&G&h,gates:9*m+6*s+2,d_cout:2*m+2,d_g:2*m+5,d_wajib:2*m+6,slices,plain:+(A>=D&&A-D>=N&&h==1)};
}

module.exports={jsModel};
