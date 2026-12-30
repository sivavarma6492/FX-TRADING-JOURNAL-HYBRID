/** Small arithmetic parser. No dynamic code execution. Percent is postfix division by 100. */
export function calculate(source:string):number{
 const text=source.replace(/\s+/g,"").replace(/×/g,"*").replace(/÷/g,"/").replace(/−/g,"-");
 if(!text||text.length>180)throw new Error("Enter an arithmetic expression.");
 let at=0;
 function sum():number{let x=product();while(text[at]==="+"||text[at]==="-"){const op=text[at++];const y=product();x=op==="+"?x+y:x-y}return x}
 function product():number{let x=unary();while(text[at]==="*"||text[at]==="/"){const op=text[at++];const y=unary();if(op==="/"&&y===0)throw new Error("Cannot divide by zero.");x=op==="*"?x*y:x/y}return x}
 function unary():number{if(text[at]==="+"||text[at]==="-"){const op=text[at++];const x=unary();return op==="-"?-x:x}let x=atom();while(text[at]==="%"){x/=100;at++}return x}
 function atom():number{if(text[at]==="("){at++;const x=sum();if(text[at++]!==")")throw new Error("Close the parentheses.");return x}const m=/^(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?/i.exec(text.slice(at));if(!m)throw new Error("Enter a valid number or expression.");at+=m[0].length;return Number(m[0])}
 const result=sum();
 if(at!==text.length||!Number.isFinite(result))throw new Error("Invalid or out-of-range result.");
 return Object.is(result,-0)?0:Number(result.toPrecision(15))
}
