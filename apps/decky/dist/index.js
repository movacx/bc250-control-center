const manifest = {"name":"BC250 Quick Access"};
const API_VERSION = 2;
const internalAPIConnection = window.__DECKY_SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED_deckyLoaderAPIInit;
if (!internalAPIConnection) {
    throw new Error('[@decky/api]: Failed to connect to the loader as as the loader API was not initialized. This is likely a bug in Decky Loader.');
}
let api;
try {
    api = internalAPIConnection.connect(API_VERSION, manifest.name);
}
catch {
    api = internalAPIConnection.connect(1, manifest.name);
    console.warn(`[@decky/api] Requested API version ${API_VERSION} but the running loader only supports version 1. Some features may not work.`);
}
if (api._version != API_VERSION) {
    console.warn(`[@decky/api] Requested API version ${API_VERSION} but the running loader only supports version ${api._version}. Some features may not work.`);
}
const callable = api.callable;
const toaster = api.toaster;
const definePlugin = (fn) => {
    return (...args) => {
        return fn(...args);
    };
};

var DefaultContext = {
  color: undefined,
  size: undefined,
  className: undefined,
  style: undefined,
  attr: undefined
};
var IconContext = SP_REACT.createContext && /*#__PURE__*/SP_REACT.createContext(DefaultContext);

var _excluded = ["attr", "size", "title"];
function _objectWithoutProperties(e, t) { if (null == e) return {}; var o, r, i = _objectWithoutPropertiesLoose(e, t); if (Object.getOwnPropertySymbols) { var n = Object.getOwnPropertySymbols(e); for (r = 0; r < n.length; r++) o = n[r], -1 === t.indexOf(o) && {}.propertyIsEnumerable.call(e, o) && (i[o] = e[o]); } return i; }
function _objectWithoutPropertiesLoose(r, e) { if (null == r) return {}; var t = {}; for (var n in r) if ({}.hasOwnProperty.call(r, n)) { if (-1 !== e.indexOf(n)) continue; t[n] = r[n]; } return t; }
function _extends() { return _extends = Object.assign ? Object.assign.bind() : function (n) { for (var e = 1; e < arguments.length; e++) { var t = arguments[e]; for (var r in t) ({}).hasOwnProperty.call(t, r) && (n[r] = t[r]); } return n; }, _extends.apply(null, arguments); }
function ownKeys(e, r) { var t = Object.keys(e); if (Object.getOwnPropertySymbols) { var o = Object.getOwnPropertySymbols(e); r && (o = o.filter(function (r) { return Object.getOwnPropertyDescriptor(e, r).enumerable; })), t.push.apply(t, o); } return t; }
function _objectSpread(e) { for (var r = 1; r < arguments.length; r++) { var t = null != arguments[r] ? arguments[r] : {}; r % 2 ? ownKeys(Object(t), true).forEach(function (r) { _defineProperty(e, r, t[r]); }) : Object.getOwnPropertyDescriptors ? Object.defineProperties(e, Object.getOwnPropertyDescriptors(t)) : ownKeys(Object(t)).forEach(function (r) { Object.defineProperty(e, r, Object.getOwnPropertyDescriptor(t, r)); }); } return e; }
function _defineProperty(e, r, t) { return (r = _toPropertyKey(r)) in e ? Object.defineProperty(e, r, { value: t, enumerable: true, configurable: true, writable: true }) : e[r] = t, e; }
function _toPropertyKey(t) { var i = _toPrimitive(t, "string"); return "symbol" == typeof i ? i : i + ""; }
function _toPrimitive(t, r) { if ("object" != typeof t || !t) return t; var e = t[Symbol.toPrimitive]; if (void 0 !== e) { var i = e.call(t, r); if ("object" != typeof i) return i; throw new TypeError("@@toPrimitive must return a primitive value."); } return ("string" === r ? String : Number)(t); }
function Tree2Element(tree) {
  return tree && tree.map((node, i) => /*#__PURE__*/SP_REACT.createElement(node.tag, _objectSpread({
    key: i
  }, node.attr), Tree2Element(node.child)));
}
function GenIcon(data) {
  return props => /*#__PURE__*/SP_REACT.createElement(IconBase, _extends({
    attr: _objectSpread({}, data.attr)
  }, props), Tree2Element(data.child));
}
function IconBase(props) {
  var elem = conf => {
    var attr = props.attr,
      size = props.size,
      title = props.title,
      svgProps = _objectWithoutProperties(props, _excluded);
    var computedSize = size || conf.size || "1em";
    var className;
    if (conf.className) className = conf.className;
    if (props.className) className = (className ? className + " " : "") + props.className;
    return /*#__PURE__*/SP_REACT.createElement("svg", _extends({
      stroke: "currentColor",
      fill: "currentColor",
      strokeWidth: "0"
    }, conf.attr, attr, svgProps, {
      className: className,
      style: _objectSpread(_objectSpread({
        color: props.color || conf.color
      }, conf.style), props.style),
      height: computedSize,
      width: computedSize,
      xmlns: "http://www.w3.org/2000/svg"
    }), title && /*#__PURE__*/SP_REACT.createElement("title", null, title), props.children);
  };
  return IconContext !== undefined ? /*#__PURE__*/SP_REACT.createElement(IconContext.Consumer, null, conf => elem(conf)) : elem(DefaultContext);
}

// THIS FILE IS AUTO GENERATED
function FaTh (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M149.333 56v80c0 13.255-10.745 24-24 24H24c-13.255 0-24-10.745-24-24V56c0-13.255 10.745-24 24-24h101.333c13.255 0 24 10.745 24 24zm181.334 240v-80c0-13.255-10.745-24-24-24H205.333c-13.255 0-24 10.745-24 24v80c0 13.255 10.745 24 24 24h101.333c13.256 0 24.001-10.745 24.001-24zm32-240v80c0 13.255 10.745 24 24 24H488c13.255 0 24-10.745 24-24V56c0-13.255-10.745-24-24-24H386.667c-13.255 0-24 10.745-24 24zm-32 80V56c0-13.255-10.745-24-24-24H205.333c-13.255 0-24 10.745-24 24v80c0 13.255 10.745 24 24 24h101.333c13.256 0 24.001-10.745 24.001-24zm-205.334 56H24c-13.255 0-24 10.745-24 24v80c0 13.255 10.745 24 24 24h101.333c13.255 0 24-10.745 24-24v-80c0-13.255-10.745-24-24-24zM0 376v80c0 13.255 10.745 24 24 24h101.333c13.255 0 24-10.745 24-24v-80c0-13.255-10.745-24-24-24H24c-13.255 0-24 10.745-24 24zm386.667-56H488c13.255 0 24-10.745 24-24v-80c0-13.255-10.745-24-24-24H386.667c-13.255 0-24 10.745-24 24v80c0 13.255 10.745 24 24 24zm0 160H488c13.255 0 24-10.745 24-24v-80c0-13.255-10.745-24-24-24H386.667c-13.255 0-24 10.745-24 24v80c0 13.255 10.745 24 24 24zM181.333 376v80c0 13.255 10.745 24 24 24h101.333c13.255 0 24-10.745 24-24v-80c0-13.255-10.745-24-24-24H205.333c-13.255 0-24 10.745-24 24z"},"child":[]}]})(props);
}function FaMoon (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M283.211 512c78.962 0 151.079-35.925 198.857-94.792 7.068-8.708-.639-21.43-11.562-19.35-124.203 23.654-238.262-71.576-238.262-196.954 0-72.222 38.662-138.635 101.498-174.394 9.686-5.512 7.25-20.197-3.756-22.23A258.156 258.156 0 0 0 283.211 0c-141.309 0-256 114.511-256 256 0 141.309 114.511 256 256 256z"},"child":[]}]})(props);
}function FaMicrochip (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M416 48v416c0 26.51-21.49 48-48 48H144c-26.51 0-48-21.49-48-48V48c0-26.51 21.49-48 48-48h224c26.51 0 48 21.49 48 48zm96 58v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42V88h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zm0 96v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42v-48h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zm0 96v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42v-48h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zm0 96v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42v-48h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zM30 376h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6zm0-96h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6zm0-96h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6zm0-96h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6z"},"child":[]}]})(props);
}function FaMemory (props) {
  return GenIcon({"attr":{"viewBox":"0 0 640 512"},"child":[{"tag":"path","attr":{"d":"M640 130.94V96c0-17.67-14.33-32-32-32H32C14.33 64 0 78.33 0 96v34.94c18.6 6.61 32 24.19 32 45.06s-13.4 38.45-32 45.06V320h640v-98.94c-18.6-6.61-32-24.19-32-45.06s13.4-38.45 32-45.06zM224 256h-64V128h64v128zm128 0h-64V128h64v128zm128 0h-64V128h64v128zM0 448h64v-26.67c0-8.84 7.16-16 16-16s16 7.16 16 16V448h128v-26.67c0-8.84 7.16-16 16-16s16 7.16 16 16V448h128v-26.67c0-8.84 7.16-16 16-16s16 7.16 16 16V448h128v-26.67c0-8.84 7.16-16 16-16s16 7.16 16 16V448h64v-96H0v96z"},"child":[]}]})(props);
}function FaHdd (props) {
  return GenIcon({"attr":{"viewBox":"0 0 576 512"},"child":[{"tag":"path","attr":{"d":"M576 304v96c0 26.51-21.49 48-48 48H48c-26.51 0-48-21.49-48-48v-96c0-26.51 21.49-48 48-48h480c26.51 0 48 21.49 48 48zm-48-80a79.557 79.557 0 0 1 30.777 6.165L462.25 85.374A48.003 48.003 0 0 0 422.311 64H153.689a48 48 0 0 0-39.938 21.374L17.223 230.165A79.557 79.557 0 0 1 48 224h480zm-48 96c-17.673 0-32 14.327-32 32s14.327 32 32 32 32-14.327 32-32-14.327-32-32-32zm-96 0c-17.673 0-32 14.327-32 32s14.327 32 32 32 32-14.327 32-32-14.327-32-32-32z"},"child":[]}]})(props);
}function FaGamepad (props) {
  return GenIcon({"attr":{"viewBox":"0 0 640 512"},"child":[{"tag":"path","attr":{"d":"M480.07 96H160a160 160 0 1 0 114.24 272h91.52A160 160 0 1 0 480.07 96zM248 268a12 12 0 0 1-12 12h-52v52a12 12 0 0 1-12 12h-24a12 12 0 0 1-12-12v-52H84a12 12 0 0 1-12-12v-24a12 12 0 0 1 12-12h52v-52a12 12 0 0 1 12-12h24a12 12 0 0 1 12 12v52h52a12 12 0 0 1 12 12zm216 76a40 40 0 1 1 40-40 40 40 0 0 1-40 40zm64-96a40 40 0 1 1 40-40 40 40 0 0 1-40 40z"},"child":[]}]})(props);
}function FaFan (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M352.57 128c-28.09 0-54.09 4.52-77.06 12.86l12.41-123.11C289 7.31 279.81-1.18 269.33.13 189.63 10.13 128 77.64 128 159.43c0 28.09 4.52 54.09 12.86 77.06L17.75 224.08C7.31 223-1.18 232.19.13 242.67c10 79.7 77.51 141.33 159.3 141.33 28.09 0 54.09-4.52 77.06-12.86l-12.41 123.11c-1.05 10.43 8.11 18.93 18.59 17.62 79.7-10 141.33-77.51 141.33-159.3 0-28.09-4.52-54.09-12.86-77.06l123.11 12.41c10.44 1.05 18.93-8.11 17.62-18.59-10-79.7-77.51-141.33-159.3-141.33zM256 288a32 32 0 1 1 32-32 32 32 0 0 1-32 32z"},"child":[]}]})(props);
}function FaExclamationTriangle (props) {
  return GenIcon({"attr":{"viewBox":"0 0 576 512"},"child":[{"tag":"path","attr":{"d":"M569.517 440.013C587.975 472.007 564.806 512 527.94 512H48.054c-36.937 0-59.999-40.055-41.577-71.987L246.423 23.985c18.467-32.009 64.72-31.951 83.154 0l239.94 416.028zM288 354c-25.405 0-46 20.595-46 46s20.595 46 46 46 46-20.595 46-46-20.595-46-46-46zm-43.673-165.346l7.418 136c.347 6.364 5.609 11.346 11.982 11.346h48.546c6.373 0 11.635-4.982 11.982-11.346l7.418-136c.375-6.874-5.098-12.654-11.982-12.654h-63.383c-6.884 0-12.356 5.78-11.981 12.654z"},"child":[]}]})(props);
}function FaCog (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M487.4 315.7l-42.6-24.6c4.3-23.2 4.3-47 0-70.2l42.6-24.6c4.9-2.8 7.1-8.6 5.5-14-11.1-35.6-30-67.8-54.7-94.6-3.8-4.1-10-5.1-14.8-2.3L380.8 110c-17.9-15.4-38.5-27.3-60.8-35.1V25.8c0-5.6-3.9-10.5-9.4-11.7-36.7-8.2-74.3-7.8-109.2 0-5.5 1.2-9.4 6.1-9.4 11.7V75c-22.2 7.9-42.8 19.8-60.8 35.1L88.7 85.5c-4.9-2.8-11-1.9-14.8 2.3-24.7 26.7-43.6 58.9-54.7 94.6-1.7 5.4.6 11.2 5.5 14L67.3 221c-4.3 23.2-4.3 47 0 70.2l-42.6 24.6c-4.9 2.8-7.1 8.6-5.5 14 11.1 35.6 30 67.8 54.7 94.6 3.8 4.1 10 5.1 14.8 2.3l42.6-24.6c17.9 15.4 38.5 27.3 60.8 35.1v49.2c0 5.6 3.9 10.5 9.4 11.7 36.7 8.2 74.3 7.8 109.2 0 5.5-1.2 9.4-6.1 9.4-11.7v-49.2c22.2-7.9 42.8-19.8 60.8-35.1l42.6 24.6c4.9 2.8 11 1.9 14.8-2.3 24.7-26.7 43.6-58.9 54.7-94.6 1.5-5.5-.7-11.3-5.6-14.1zM256 336c-44.1 0-80-35.9-80-80s35.9-80 80-80 80 35.9 80 80-35.9 80-80 80z"},"child":[]}]})(props);
}function FaClock (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M256,8C119,8,8,119,8,256S119,504,256,504,504,393,504,256,393,8,256,8Zm92.49,313h0l-20,25a16,16,0,0,1-22.49,2.5h0l-67-49.72a40,40,0,0,1-15-31.23V112a16,16,0,0,1,16-16h32a16,16,0,0,1,16,16V256l58,42.5A16,16,0,0,1,348.49,321Z"},"child":[]}]})(props);
}function FaBolt (props) {
  return GenIcon({"attr":{"viewBox":"0 0 320 512"},"child":[{"tag":"path","attr":{"d":"M296 160H180.6l42.6-129.8C227.2 15 215.7 0 200 0H56C44 0 33.8 8.9 32.2 20.8l-32 240C-1.7 275.2 9.5 288 24 288h118.7L96.6 482.5c-3.6 15.2 8 29.5 23.3 29.5 8.4 0 16.4-4.4 20.8-12l176-304c9.3-15.9-2.2-36-20.7-36z"},"child":[]}]})(props);
}

// THIS FILE IS AUTO GENERATED
function LuTrash2 (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M3 6h18"},"child":[]},{"tag":"path","attr":{"d":"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"},"child":[]},{"tag":"path","attr":{"d":"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"},"child":[]},{"tag":"line","attr":{"x1":"10","x2":"10","y1":"11","y2":"17"},"child":[]},{"tag":"line","attr":{"x1":"14","x2":"14","y1":"11","y2":"17"},"child":[]}]})(props);
}function LuSlidersHorizontal (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"line","attr":{"x1":"21","x2":"14","y1":"4","y2":"4"},"child":[]},{"tag":"line","attr":{"x1":"10","x2":"3","y1":"4","y2":"4"},"child":[]},{"tag":"line","attr":{"x1":"21","x2":"12","y1":"12","y2":"12"},"child":[]},{"tag":"line","attr":{"x1":"8","x2":"3","y1":"12","y2":"12"},"child":[]},{"tag":"line","attr":{"x1":"21","x2":"16","y1":"20","y2":"20"},"child":[]},{"tag":"line","attr":{"x1":"12","x2":"3","y1":"20","y2":"20"},"child":[]},{"tag":"line","attr":{"x1":"14","x2":"14","y1":"2","y2":"6"},"child":[]},{"tag":"line","attr":{"x1":"8","x2":"8","y1":"10","y2":"14"},"child":[]},{"tag":"line","attr":{"x1":"16","x2":"16","y1":"18","y2":"22"},"child":[]}]})(props);
}function LuSettings (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"},"child":[]},{"tag":"circle","attr":{"cx":"12","cy":"12","r":"3"},"child":[]}]})(props);
}function LuMoon (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"},"child":[]}]})(props);
}function LuMicrochip (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M18 12h2"},"child":[]},{"tag":"path","attr":{"d":"M18 16h2"},"child":[]},{"tag":"path","attr":{"d":"M18 20h2"},"child":[]},{"tag":"path","attr":{"d":"M18 4h2"},"child":[]},{"tag":"path","attr":{"d":"M18 8h2"},"child":[]},{"tag":"path","attr":{"d":"M4 12h2"},"child":[]},{"tag":"path","attr":{"d":"M4 16h2"},"child":[]},{"tag":"path","attr":{"d":"M4 20h2"},"child":[]},{"tag":"path","attr":{"d":"M4 4h2"},"child":[]},{"tag":"path","attr":{"d":"M4 8h2"},"child":[]},{"tag":"path","attr":{"d":"M8 2a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2h-1.5c-.276 0-.494.227-.562.495a2 2 0 0 1-3.876 0C9.994 2.227 9.776 2 9.5 2z"},"child":[]}]})(props);
}function LuMemoryStick (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M6 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M10 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M14 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M18 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M8 11V9"},"child":[]},{"tag":"path","attr":{"d":"M16 11V9"},"child":[]},{"tag":"path","attr":{"d":"M12 11V9"},"child":[]},{"tag":"path","attr":{"d":"M2 15h20"},"child":[]},{"tag":"path","attr":{"d":"M2 7a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v1.1a2 2 0 0 0 0 3.837V17a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-5.1a2 2 0 0 0 0-3.837Z"},"child":[]}]})(props);
}function LuLayoutGrid (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"rect","attr":{"width":"7","height":"7","x":"3","y":"3","rx":"1"},"child":[]},{"tag":"rect","attr":{"width":"7","height":"7","x":"14","y":"3","rx":"1"},"child":[]},{"tag":"rect","attr":{"width":"7","height":"7","x":"14","y":"14","rx":"1"},"child":[]},{"tag":"rect","attr":{"width":"7","height":"7","x":"3","y":"14","rx":"1"},"child":[]}]})(props);
}function LuGrid3X3 (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"rect","attr":{"width":"18","height":"18","x":"3","y":"3","rx":"2"},"child":[]},{"tag":"path","attr":{"d":"M3 9h18"},"child":[]},{"tag":"path","attr":{"d":"M3 15h18"},"child":[]},{"tag":"path","attr":{"d":"M9 3v18"},"child":[]},{"tag":"path","attr":{"d":"M15 3v18"},"child":[]}]})(props);
}function LuGamepad2 (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"line","attr":{"x1":"6","x2":"10","y1":"11","y2":"11"},"child":[]},{"tag":"line","attr":{"x1":"8","x2":"8","y1":"9","y2":"13"},"child":[]},{"tag":"line","attr":{"x1":"15","x2":"15.01","y1":"12","y2":"12"},"child":[]},{"tag":"line","attr":{"x1":"18","x2":"18.01","y1":"10","y2":"10"},"child":[]},{"tag":"path","attr":{"d":"M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5z"},"child":[]}]})(props);
}function LuFan (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M10.827 16.379a6.082 6.082 0 0 1-8.618-7.002l5.412 1.45a6.082 6.082 0 0 1 7.002-8.618l-1.45 5.412a6.082 6.082 0 0 1 8.618 7.002l-5.412-1.45a6.082 6.082 0 0 1-7.002 8.618l1.45-5.412Z"},"child":[]},{"tag":"path","attr":{"d":"M12 12v.01"},"child":[]}]})(props);
}function LuCpu (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"rect","attr":{"width":"16","height":"16","x":"4","y":"4","rx":"2"},"child":[]},{"tag":"rect","attr":{"width":"6","height":"6","x":"9","y":"9","rx":"1"},"child":[]},{"tag":"path","attr":{"d":"M15 2v2"},"child":[]},{"tag":"path","attr":{"d":"M15 20v2"},"child":[]},{"tag":"path","attr":{"d":"M2 15h2"},"child":[]},{"tag":"path","attr":{"d":"M2 9h2"},"child":[]},{"tag":"path","attr":{"d":"M20 15h2"},"child":[]},{"tag":"path","attr":{"d":"M20 9h2"},"child":[]},{"tag":"path","attr":{"d":"M9 2v2"},"child":[]},{"tag":"path","attr":{"d":"M9 20v2"},"child":[]}]})(props);
}function LuActivity (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"},"child":[]}]})(props);
}

const tokens = {
    colors: {
        panel: "#171717",
        panel_alt: "#1F1F1F",
        panel_raised: "#242424",
        border: "#343434",
        border_soft: "#292929",
        border_strong: "#4A4A4A",
        text: "#F2F2F2",
        muted: "#B4B4B4",
        subtle: "#8E8E8E",
        disabled_text: "#707070",
        // Controller focus ring only. Deliberately fixed and not part of the
        // accent setting: it is the "where am I" indicator, and it must read the
        // same regardless of which accent color the player picked for the rest
        // of the interface.
        focus: "#FFFFFF",
        focus_soft: "rgba(255, 255, 255, 0.18)",
        // Brand accent (selection / primary action). Mirrors DARK_COLORS.orange.
        selection: "#38291D",
        // Pending / needs-attention. Deliberately not orange — see note above.
        // selection_border is now used exclusively for the CU grid's pending
        // indicator (see index.tsx CuEditor), so it shares this value.
        amber: "#E0A83E",
        amber_soft: "#3A2E12",
        progress_track: "#2A2A2A",
        console_bg: "#0A0A0A",
        blue: "#5B8DEF",
        blue_soft: "#1D2A3D",
        purple: "#B39DFF",
        purple_soft: "#2B2440",
        orange: "#F0A45D",
        orange_soft: "#38291D",
        cyan: "#56C7D4",
        cyan_soft: "#183137",
        green: "#5CBF78",
        green_soft: "#1B3224",
        red: "#FF6B64",
        red_soft: "#3A2020"}};

var codes = [
	{
		code: "BC250-PKG-009",
		markers: [
			"failed to commit transaction .transaction aborted"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-GPU-009",
		markers: [
			"Cyan Skillfish GPU not found at expected PCI bus"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-GPU-008",
		markers: [
			"must be active before changing its voltage curve"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-CONTAINER-001",
		markers: [
			"insufficient UIDs or GIDs available in user namespace",
			"has no subordinate user and group IDs"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-FAN-003",
		markers: [
			"chip ID 0xffff is outside the Nuvoton"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PKG-008",
		markers: [
			"Some index files failed to download"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-BUILD-001",
		markers: [
			"STEAMOS_BUILD_RUNTIME_INCOMPATIBLE"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-CMD-001",
		markers: [
		],
		exit_statuses: [
			31,
			47,
			48,
			127
		],
		retryable: false
	},
	{
		code: "BC250-TERMINAL-001",
		markers: [
		],
		exit_statuses: [
			126
		],
		retryable: false
	},
	{
		code: "BC250-DATA-001",
		markers: [
		],
		exit_statuses: [
			65
		],
		retryable: false
	},
	{
		code: "BC250-GENERAL-001",
		markers: [
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-BUILD-005",
		markers: [
			"STEAMOS_AMDGPU_ABI_UNVERIFIABLE",
			"skipping ABI check (stock module or objdump unavailable)"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-GFX-001",
		markers: [
			"a release is already installed"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PKG-005",
		markers: [
			"failed to retrieve some files"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-WINE-001",
		markers: [
			"could not load kernel32.dll"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PKG-006",
		markers: [
			"corrupted package .checksum",
			"BC-250 repository is serving a damaged package"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-BUILD-002",
		markers: [
			"STEAMOS_AMDGPU_BUILD_FAILED"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-IMMUTABLE-002",
		markers: [
			"could not create directory",
			"pacman database is still read-only"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-TOOLKIT-001",
		markers: [
			"REAL_TOOLKIT_PYTHON_GLIBC"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-SERVICE-003",
		markers: [
			"QUICK_ACCESS_GPU_SERVICE",
			"QUICK_ACCESS_GPU_CONFLICT"
		],
		exit_statuses: [
			69
		],
		retryable: false
	},
	{
		code: "BC250-UMR-001",
		markers: [
			"UMR still does not start",
			"umr is installed but does not start"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-KERNEL-002",
		markers: [
			"does not apply to linux-"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-WINE-002",
		markers: [
			"cannot execute: required file not found",
			"cannot be executed here"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-CONFIG-001",
		markers: [
			"QUICK_ACCESS_GPU_CONFIG",
			"Cyan configuration is not usable",
			"QUICK_ACCESS_GPU_SAFE_POINT: invalid TOML ceiling"
		],
		exit_statuses: [
			78
		],
		retryable: false
	},
	{
		code: "BC250-PKG-007",
		markers: [
			"database already registered",
			"Database should be null"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-IMMUTABLE-001",
		markers: [
			"SteamOS reports a writable root",
			"SteamOS read-only state",
			"Failed to restore SteamOS read-only protection",
			"systemd-sysext or another immutable layer"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PERM-001",
		markers: [
			"QUICK_ACCESS_PRIVILEGE",
			"cyan-skillfish-governor-smu': Read-only file system"
		],
		exit_statuses: [
			11,
			13,
			14,
			15,
			16,
			17,
			71,
			77
		],
		retryable: false
	},
	{
		code: "BC250-RESOURCE-001",
		markers: [
			"fork: retry: Resource temporarily unavailable",
			"fork: Resource temporarily unavailable",
			"Cannot allocate memory"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-STORAGE-001",
		markers: [
			"MB free and this needs",
			"SteamOS keeps /var small",
			"not enough free space on",
			"Insufficient disk space",
			"no space left on device",
			"No space left on device"
		],
		exit_statuses: [
			73,
			74
		],
		retryable: false
	},
	{
		code: "BC250-UPSCALE-003",
		markers: [
			"helixsr-setup. error:",
			"The network was not built. HelixSR is installed"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PROTON-001",
		markers: [
			"STEAMOS_PROTON_FAILED"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-CU-001",
		markers: [
			"QUICK_ACCESS_CU_TABLE",
			"QUICK_ACCESS_CU_KERNEL",
			"QUICK_ACCESS_CU_MODE",
			"QUICK_ACCESS_CU_BACKEND",
			"QUICK_ACCESS_CU_SERVICE_REMOVE",
			"QUICK_ACCESS_CU_STATE",
			"QUICK_ACCESS_CU_VERIFY",
			"QUICK_ACCESS_CU_SERVICE_PROFILE",
			"QUICK_ACCESS_CU_SERVICE_VERIFY"
		],
		exit_statuses: [
			30,
			62,
			63
		],
		retryable: false
	},
	{
		code: "BC250-TIMEOUT-001",
		markers: [
			"QUICK_ACCESS_TIMEOUT",
			"GDDR6 patch did not finish in time",
			"Timeout was reached"
		],
		exit_statuses: [
			124,
			125
		],
		retryable: false
	},
	{
		code: "BC250-KERNEL-001",
		markers: [
			"kernel and headers do not match",
			"headers for exactly",
			"headers for another kernel",
			"exact Neptune headers",
			"replaced the running kernel",
			"Module/kernel mismatch",
			"Could not read vermagic",
			"installed for the active kernel",
			"match the active immutable kernel",
			"nct6687 build failed",
			"DKMS installation did not produce a module",
			"PWM build prerequisites",
			"nct6687.ko was not produced",
			"nct6687 is not available for",
			"kernel-devel mismatch",
			"matching kernel-devel is unavailable",
			"rebuilt nct6687 has vermagic"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-CPUTOOL-001",
		markers: [
			"CPU_PAYLOAD_REFUSED"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-UPSTREAM-404",
		markers: [
			"returned error: 404"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-BUILD-004",
		markers: [
			"unable to find library -lgcc_s",
			"cannot find -lgcc_s"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-WORKFLOW-001",
		markers: [
			"per-game install unexpectedly enabled the driver system-wide",
			"the reviewed SteamOS kernel backend supports",
			"QUICK_ACCESS_GDDR6"
		],
		exit_statuses: [
			66
		],
		retryable: false
	},
	{
		code: "BC250-PERM-002",
		markers: [
			"Untrusted helper dependency:",
			"is not protected by root:",
			"CU executor is missing or untrusted",
			"HELPER_UNTRUSTED:"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-VRAM-001",
		markers: [
			"QUICK_ACCESS_VRAM"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PKG-001",
		markers: [
			"unable to lock database",
			"could not lock database",
			"Could not get lock",
			"database is locked",
			"Waiting for cache lock",
			"System management is locked by the application",
			"so pacman is busy"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-DBUS-001",
		markers: [
			"QUICK_ACCESS_GPU_DBUS",
			"D-Bus name is unavailable",
			"Cyan D-Bus policy",
			"busctl is required for Cyan"
		],
		exit_statuses: [
			22
		],
		retryable: false
	},
	{
		code: "BC250-AUTH-002",
		markers: [
			"incorrect password attempt",
			"sudo: timed out reading password",
			"sudo: a password is required",
			"Error executing command as another user: Not authorized",
			"QUICK_ACCESS_AUTH"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-TTM-001",
		markers: [
			"QUICK_ACCESS_TTM"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PKG-004",
		markers: [
			"nothing provides",
			"has unmet dependencies",
			"Unmet dependencies",
			"unable to satisfy dependency",
			"could not satisfy dependencies",
			"error: target not found",
			"Packages not found",
			"Could not depsolve transaction"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-CPU-001",
		markers: [
			"QUICK_ACCESS_CPU",
			"QUICK_ACCESS_CPU_VERIFY",
			"QUICK_ACCESS_CPU_SERVICE",
			"QUICK_ACCESS_CPU_SCALE_VERIFY",
			"stress is required by bc250-detect",
			"Run automatic detection at this exact frequency",
			"Manual scale must reuse the detected thermal limit",
			"bc250-detect returned values outside the requested",
			"bc250-detect did not produce a valid configuration",
			"smu returned status 0x"
		],
		exit_statuses: [
			50,
			51,
			52,
			53,
			54,
			55,
			57,
			60,
			80,
			81,
			82,
			83,
			84,
			85,
			86,
			87,
			88,
			89,
			91,
			93,
			94
		],
		retryable: false
	},
	{
		code: "BC250-HW-001",
		markers: [
			"probe with driver amdgpu failed",
			"The GPU driver (amdgpu) did not start",
			"invalid ip discovery binary signature",
			"HARDWARE_CONTEXT",
			"QUICK_ACCESS_CONTEXT",
			"13fe was not found",
			"13fe was not detected",
			"13FE was not detected",
			"expected PCI bus location"
		],
		exit_statuses: [
			10,
			12,
			18,
			19
		],
		retryable: false
	},
	{
		code: "BC250-GPU-001",
		markers: [
			"QUICK_ACCESS_GPU_BUSY",
			"gpu_busy_percent"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-HELPER-001",
		markers: [
			"CU_HELPER_MISSING",
			"CU_BACKEND_UNTRUSTED",
			"CPU_BACKEND_MISSING",
			"HELPER_PRIVILEGE",
			"CPU_BACKEND_UNTRUSTED",
			"QUICK_ACCESS_GPU_HELPER",
			"HELPER_UNTRUSTED",
			"reviewed root-owned SteamOS graphics backend is unavailable or changed",
			"protected BC250 OpenRC service helper is missing",
			"protected GDDR6 patch helper is not installed",
			"installation permission repair is unavailable",
			"install the local name repair helper",
			"install the LAN firewall helper",
			"to install the protected system setup helper"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-NET-001",
		markers: [
			"Unable to download",
			"Reviewed source commit is unavailable after fetch",
			"Reviewed source revision could not be checked out",
			"computed checksum did NOT match",
			"Could not resolve host",
			"Temporary failure in name resolution",
			"nghttp2 shuts down connection",
			"FRAME_SIZE_ERROR",
			"returned error: 5",
			"Could not connect to server for",
			"Failed to connect to copr.fedorainfracloud.org",
			"Connection timed out",
			"Operation timed out",
			"Recv failure: Connection reset",
			"Send failure: Connection reset"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-FAN-001",
		markers: [
			"QUICK_ACCESS_FAN",
			"fan/PWM hwmon",
			"usable nct6687 module",
			"nct6687d PWM driver workflow",
			"nct6687 could not be loaded",
			"persisted nct6687 source is missing"
		],
		exit_statuses: [
			25,
			26,
			27,
			40,
			46
		],
		retryable: false
	},
	{
		code: "BC250-PKG-002",
		markers: [
			"signature from \"",
			"invalid or corrupted package",
			"unknown public key",
			"unknown trust",
			"GPG check FAILED",
			"package keyring could not be refreshed",
			"cannot be verified and repo",
			"DIGESTS SIGNATURE: BAD",
			"FIRMA: INCORRECTO",
			"FIRMA:  INCORRECTO"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-UPSCALE-002",
		markers: [
			"has anti-cheat",
			"anticheat-ok"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-RANGE-001",
		markers: [
			"QUICK_ACCESS_GPU_PROFILE",
			"QUICK_ACCESS_GPU_SAFE_POINT",
			"QUICK_ACCESS_GPU_HIGH_POINTS",
			"QUICK_ACCESS_GPU_ALLOWED",
			"QUICK_ACCESS_GPU_VOLTAGE",
			"target must be an even value from 24 through 40",
			"QUICK_ACCESS_GPU_VERIFY",
			"QUICK_ACCESS_CPU_SCALE",
			"Frequency must be between",
			"VID must be between",
			"Temperature must be between",
			"QAM CPU frequency must be",
			"QAM CPU VID must be",
			"QAM CPU detection uses a fixed",
			"HELPER_RANGE"
		],
		exit_statuses: [
			20,
			21,
			23,
			24,
			34,
			35,
			37,
			38,
			39,
			41,
			42,
			43,
			44,
			45,
			56,
			92
		],
		retryable: false
	},
	{
		code: "BC250-FAN-002",
		markers: [
			"FAN_EXTERNAL",
			"QUICK_ACCESS_FAN_EXTERNAL"
		],
		exit_statuses: [
			58
		],
		retryable: false
	},
	{
		code: "BC250-BUSY-001",
		markers: [
			"Transaction in progress",
			"another BC250 system preparation is already running",
			"Another BC250 system setup change is running",
			"index.lock': File exists",
			"Another git process seems to be running",
			"smu returned status 0x00",
			"smu returned status 0xFC",
			"smu timed out after",
			"SMU_IN_USE"
		],
		exit_statuses: [
			75
		],
		retryable: false
	},
	{
		code: "BC250-GPU-005",
		markers: [
			"patched_gpu_metrics",
			"patched_freq_metrics",
			"move_mount",
			"mount --bind"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-PROTOCOL-001",
		markers: [
			"Missing action.",
			"Unknown action.",
			"expects:",
			"does not accept arguments",
			"accepts only",
			"HELPER_USAGE",
			"QUICK_ACCESS_CU_SERVICE:",
			"QUICK_ACCESS_CPU_SERVICE:",
			"are different versions.",
			"disagrees with this system about",
			"was built for contract revision",
			"protocol is incompatible",
			"shared contract is not installed",
			"shared contract is not a protected root-owned file",
			"shared contract could not be read"
		],
		exit_statuses: [
			2,
			3,
			28,
			29,
			32,
			33,
			36,
			49,
			70,
			90
		],
		retryable: false
	},
	{
		code: "BC250-BUILD-003",
		markers: [
			"compilation terminated.",
			"collect2: error",
			"ninja: build stopped",
			"ld returned 1 exit status",
			"] Error ",
			"Failed to build AIC8800 modules."
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-RUNTIME-001",
		markers: [
			"GLIBCXX_",
			"CXXABI_",
			"GLIBC_2."
		],
		exit_statuses: [
		],
		retryable: false
	}
];
var markers_longest_first = [
	"reviewed root-owned SteamOS graphics backend is unavailable or changed",
	"per-game install unexpectedly enabled the driver system-wide",
	"skipping ABI check (stock module or objdump unavailable)",
	"Error executing command as another user: Not authorized",
	"insufficient UIDs or GIDs available in user namespace",
	"cyan-skillfish-governor-smu': Read-only file system",
	"another BC250 system preparation is already running",
	"shared contract is not a protected root-owned file",
	"Manual scale must reuse the detected thermal limit",
	"bc250-detect returned values outside the requested",
	"bc250-detect did not produce a valid configuration",
	"failed to commit transaction .transaction aborted",
	"QUICK_ACCESS_GPU_SAFE_POINT: invalid TOML ceiling",
	"Reviewed source commit is unavailable after fetch",
	"Reviewed source revision could not be checked out",
	"Cyan Skillfish GPU not found at expected PCI bus",
	"must be active before changing its voltage curve",
	"protected BC250 OpenRC service helper is missing",
	"The network was not built. HelixSR is installed",
	"target must be an even value from 24 through 40",
	"Run automatic detection at this exact frequency",
	"System management is locked by the application",
	"BC-250 repository is serving a damaged package",
	"Failed to restore SteamOS read-only protection",
	"Failed to connect to copr.fedorainfracloud.org",
	"fork: retry: Resource temporarily unavailable",
	"protected GDDR6 patch helper is not installed",
	"installation permission repair is unavailable",
	"Another BC250 system setup change is running",
	"to install the protected system setup helper",
	"the reviewed SteamOS kernel backend supports",
	"DKMS installation did not produce a module",
	"systemd-sysext or another immutable layer",
	"cannot execute: required file not found",
	"Another git process seems to be running",
	"fork: Resource temporarily unavailable",
	"package keyring could not be refreshed",
	"has no subordinate user and group IDs",
	"chip ID 0xffff is outside the Nuvoton",
	"The GPU driver (amdgpu) did not start",
	"invalid ip discovery binary signature",
	"matching kernel-devel is unavailable",
	"install the local name repair helper",
	"Temporary failure in name resolution",
	"Some index files failed to download",
	"CU executor is missing or untrusted",
	"umr is installed but does not start",
	"persisted nct6687 source is missing",
	"GDDR6 patch did not finish in time",
	"stress is required by bc250-detect",
	"pacman database is still read-only",
	"STEAMOS_BUILD_RUNTIME_INCOMPATIBLE",
	"shared contract could not be read",
	"match the active immutable kernel",
	"Cyan configuration is not usable",
	"disagrees with this system about",
	"shared contract is not installed",
	"sudo: timed out reading password",
	"Failed to build AIC8800 modules.",
	"was built for contract revision",
	"QUICK_ACCESS_CU_SERVICE_PROFILE",
	"kernel and headers do not match",
	"installed for the active kernel",
	"probe with driver amdgpu failed",
	"install the LAN firewall helper",
	"SteamOS reports a writable root",
	"computed checksum did NOT match",
	"Could not connect to server for",
	"STEAMOS_AMDGPU_ABI_UNVERIFIABLE",
	"could not satisfy dependencies",
	"Could not depsolve transaction",
	"QAM CPU detection uses a fixed",
	"QUICK_ACCESS_CU_SERVICE_REMOVE",
	"QUICK_ACCESS_CU_SERVICE_VERIFY",
	"Recv failure: Connection reset",
	"Send failure: Connection reset",
	"unable to find library -lgcc_s",
	"a release is already installed",
	"QUICK_ACCESS_CPU_SCALE_VERIFY",
	"failed to retrieve some files",
	"nghttp2 shuts down connection",
	"Untrusted helper dependency:",
	"unable to satisfy dependency",
	"QUICK_ACCESS_GPU_HIGH_POINTS",
	"nct6687d PWM driver workflow",
	"nct6687 is not available for",
	"rebuilt nct6687 has vermagic",
	"sudo: a password is required",
	"invalid or corrupted package",
	"could not load kernel32.dll",
	"busctl is required for Cyan",
	"QUICK_ACCESS_GPU_SAFE_POINT",
	"Temperature must be between",
	"nct6687 could not be loaded",
	"replaced the running kernel",
	"nct6687.ko was not produced",
	"database already registered",
	"corrupted package .checksum",
	"cannot be verified and repo",
	"STEAMOS_AMDGPU_BUILD_FAILED",
	"headers for another kernel",
	"incorrect password attempt",
	"could not create directory",
	"is not protected by root:",
	"QUICK_ACCESS_GPU_CONFLICT",
	"does not accept arguments",
	"QUICK_ACCESS_CPU_SERVICE:",
	"D-Bus name is unavailable",
	"Frequency must be between",
	"QAM CPU frequency must be",
	"QUICK_ACCESS_FAN_EXTERNAL",
	"expected PCI bus location",
	"ld returned 1 exit status",
	"REAL_TOOLKIT_PYTHON_GLIBC",
	"QUICK_ACCESS_GPU_SERVICE",
	"SteamOS keeps /var small",
	"not enough free space on",
	"index.lock': File exists",
	"smu returned status 0x00",
	"smu returned status 0xFC",
	"QUICK_ACCESS_CU_SERVICE:",
	"protocol is incompatible",
	"QUICK_ACCESS_GPU_PROFILE",
	"QUICK_ACCESS_GPU_ALLOWED",
	"QUICK_ACCESS_GPU_VOLTAGE",
	"UMR still does not start",
	"QUICK_ACCESS_CPU_SERVICE",
	"does not apply to linux-",
	"unable to lock database",
	"could not lock database",
	"error: target not found",
	"cannot be executed here",
	"Insufficient disk space",
	"no space left on device",
	"No space left on device",
	"Transaction in progress",
	"QUICK_ACCESS_GPU_CONFIG",
	"are different versions.",
	"QUICK_ACCESS_GPU_VERIFY",
	"QUICK_ACCESS_CU_BACKEND",
	"Could not read vermagic",
	"PWM build prerequisites",
	"QUICK_ACCESS_CPU_VERIFY",
	"QUICK_ACCESS_GPU_HELPER",
	"Database should be null",
	"SteamOS read-only state",
	"compilation terminated.",
	"QUICK_ACCESS_PRIVILEGE",
	"Cannot allocate memory",
	"Waiting for cache lock",
	"has unmet dependencies",
	"MB free and this needs",
	"QUICK_ACCESS_CPU_SCALE",
	"QUICK_ACCESS_CU_KERNEL",
	"QUICK_ACCESS_CU_VERIFY",
	"Module/kernel mismatch",
	"smu returned status 0x",
	"DIGESTS SIGNATURE: BAD",
	"Could not resolve host",
	"helixsr-setup. error:",
	"QUICK_ACCESS_GPU_DBUS",
	"QUICK_ACCESS_CU_TABLE",
	"QUICK_ACCESS_CU_STATE",
	"usable nct6687 module",
	"exact Neptune headers",
	"kernel-devel mismatch",
	"13fe was not detected",
	"13FE was not detected",
	"QUICK_ACCESS_GPU_BUSY",
	"CPU_BACKEND_UNTRUSTED",
	"STEAMOS_PROTON_FAILED",
	"QUICK_ACCESS_TIMEOUT",
	"patched_freq_metrics",
	"QUICK_ACCESS_CU_MODE",
	"nct6687 build failed",
	"QUICK_ACCESS_CONTEXT",
	"CU_BACKEND_UNTRUSTED",
	"Connection timed out",
	"ninja: build stopped",
	"Timeout was reached",
	"smu timed out after",
	"patched_gpu_metrics",
	"VID must be between",
	"QAM CPU VID must be",
	"headers for exactly",
	"CPU_PAYLOAD_REFUSED",
	"CPU_BACKEND_MISSING",
	"returned error: 404",
	"Operation timed out",
	"cannot find -lgcc_s",
	"Could not get lock",
	"database is locked",
	"Unmet dependencies",
	"Packages not found",
	"13fe was not found",
	"unknown public key",
	"FIRMA:  INCORRECTO",
	"Unable to download",
	"QUICK_ACCESS_GDDR6",
	"HELPER_UNTRUSTED:",
	"QUICK_ACCESS_VRAM",
	"so pacman is busy",
	"Cyan D-Bus policy",
	"QUICK_ACCESS_AUTH",
	"CU_HELPER_MISSING",
	"FIRMA: INCORRECTO",
	"returned error: 5",
	"QUICK_ACCESS_TTM",
	"nothing provides",
	"QUICK_ACCESS_FAN",
	"QUICK_ACCESS_CPU",
	"HARDWARE_CONTEXT",
	"gpu_busy_percent",
	"HELPER_PRIVILEGE",
	"HELPER_UNTRUSTED",
	"signature from \"",
	"GPG check FAILED",
	"FRAME_SIZE_ERROR",
	"Missing action.",
	"Unknown action.",
	"collect2: error",
	"has anti-cheat",
	"fan/PWM hwmon",
	"unknown trust",
	"anticheat-ok",
	"accepts only",
	"HELPER_USAGE",
	"mount --bind",
	"HELPER_RANGE",
	"FAN_EXTERNAL",
	"SMU_IN_USE",
	"move_mount",
	"expects:",
	"] Error ",
	"GLIBCXX_",
	"GLIBC_2.",
	"CXXABI_"
];
var errorCatalog = {
	codes: codes,
	markers_longest_first: markers_longest_first
};

var sleepDiskStorage$7 = "Auf Laufwerk";
var sleepEightCores$7 = "8 Kerne";
var sleepInstant$7 = "Sofort";
var sleepHibernateStatus$7 = "S4-Ruhezustand";
var waitingForSample$7 = "Warte auf Messwert";
var accentBlue$7 = "Blau";
var accentColor$7 = "Akzentfarbe";
var accentCyan$7 = "Cyan";
var accentGreen$7 = "Grün";
var accentOrange$7 = "Orange";
var accentPurple$7 = "Lila";
var accentWhite$7 = "Weiß";
var aceHint$7 = "Zeit auf den Compute-Queues, von amdgpu gelesen, mit jedem Treiber: MastaGs Mesa (Async Compute standardmäßig an) oder der GFX1013-Build der App. Steigt nur, wenn ein Spiel Async Compute wirklich nutzt.";
var aceInUse$7 = "Async compute (ACE) aktiv";
var aceMeasuring$7 = "Wird gemessen…";
var advanced$7 = "Erweitert";
var allSensors$7 = "Alle";
var apply$7 = "Anwenden";
var applyAutomatically$7 = "Beim Spielstart anwenden";
var applyChanges$7 = "Änderungen anwenden";
var assignProfile$7 = "Profil zuweisen";
var automatic$7 = "Automatisch";
var automaticApplyWarning$7 = "bc250-detect testet die CPU unter Last, leitet die Skalierung ab und wendet nur das gefundene Ergebnis an. Überwachen Sie Temperaturen und Stabilität.";
var board$7 = "Board";
var boardSetup$7 = "Board-Einrichtung";
var busyAction$7 = "Warten Sie, bis der aktuelle Vorgang abgeschlossen ist, aktualisieren Sie ihn und versuchen Sie es einmal erneut.";
var busyCause$7 = "Eine frühere Presse, ein Desktop-Workflow oder ein externes Toolkit hält die Hardware-Sperre weiterhin aufrecht.";
var busyFailed$7 = "Ein weiterer BC250-Vorgang wird noch ausgeführt.";
var cancel$7 = "Abbrechen";
var channel$7 = "PWM-Kanal";
var close$7 = "Entlassen";
var compatApply$7 = "Kompatibilität anwenden";
var compatConfirm$7 = "Cyan wird neu gestartet, um dies zu übernehmen. Hat es geantwortet, wird Ihr aktueller Frequenzbereich wiederhergestellt.";
var compatFixFrequency$7 = "Frequenzen korrigieren";
var compatFixMetrics$7 = "Metriken korrigieren";
var compatHint$7 = "Ändern Sie dies nur, wenn die obigen Werte falsch aussehen.";
var compatNeedsCyan$7 = "Installiere Cyan (oder stoppe Oberon) im Desktop-Modus, um dies zu ändern.";
var compatProcessWarning$7 = "Die Messung process geht jede offene Datei jedes Programms durch. Solange ein Spiel läuft, antwortet Cyan nicht mehr: Bereich, +2000-MHz-Punkte und Spannungslabor funktionieren erst wieder, wenn das Spiel beendet ist. busy-flag ist die Voreinstellung.";
var compatSetMethod$7 = "Governor-Methode";
var compatTitle$7 = "Kompatibilität";
var compatTemperature$7 = "Temperaturmessung";
var compatUsage$7 = "Auslastungsmessung";
var compute$7 = "RECHENEINHEITEN";
var controller$7 = "Controller";
var cpuApplyAuto$7 = "OC anwenden · automatische Skalierung";
var cpuApplyManual$7 = "OC anwenden · manuelle Skalierung";
var cpuApplying$7 = "Anwenden der CPU-Übertaktung";
var cpuCause$7 = "Der Detektor, die Belastungsabhängigkeit, der SMU-Helfer oder das ausgewählte Profil wurden nicht sicher abgeschlossen.";
var cpuDetectHelp$7 = "Kalibriert unter Last und wendet das exakte Ergebnis an";
var cpuDetected$7 = "Erkannte Konfiguration";
var cpuFrequency$7 = "Zielfrequenz";
var cpuGuidance$7 = "Überprüfen Sie das validierte Profil im Desktop-Modus.";
var cpuHelperUnavailable$7 = "Der geschützte CPU-Helper ist nicht verfügbar.";
var cpuLiveClock$7 = "Live-Frequenz";
var cpuManual$7 = "Manuelle Skala";
var cpuManualHelp$7 = "Erfordert eine automatische Erkennung bei dieser Frequenz";
var cpuNeedsDetection$7 = "Führen Sie eine temporäre Erkennung durch, bevor Sie ein Profil anwenden oder speichern.";
var cpuOperationFailed$7 = "Der CPU-Vorgang ist fehlgeschlagen.";
var cpuPleaseWait$7 = "Bitte warten · der Test läuft";
var cpuScale$7 = "SMU-Skala";
var cpuStatusUnavailable$7 = "Der geschützte CPU-Status konnte nicht gelesen werden.";
var cpuTarget$7 = "Ziel";
var cpuTrial$7 = "SMU-Detektor · thermische Grenze";
var cpuVerifyAction$7 = "Führen Sie im aktuellen Startvorgang eine automatische Erkennung für genau diese Frequenz durch, bevor Sie ihn speichern.";
var cpuVerifyCause$7 = "Der Nachweis des Same-Boot-Detektors fehlt oder entspricht nicht der angeforderten Häufigkeit und Skalierung.";
var cpuVerifyFailed$7 = "Das CPU-Ergebnis konnte nicht überprüft werden.";
var cpuVidCeiling$7 = "1325 mV ist die absolute Obergrenze und kein empfohlener Zielwert. Upstream empfiehlt, unter 1300 mV zu bleiben.";
var cpuVoltage$7 = "Maximale VID";
var cuBackendAction$7 = "Bereiten Sie UMR im Desktop-Modus vor und synchronisieren Sie dann die Live-Karte CU erneut.";
var cuBackendCause$7 = "UMR, seine GPU-Datenbank oder der Live-Manager stimmen nicht mit dem laufenden Stack überein.";
var cuBackendFailed$7 = "Das Compute Units-Backend ist nicht bereit.";
var cuCause$7 = "Die angeforderte WGP-Karte und die Live-AMDGPU-Topologie stimmten nicht überein.";
var cuGuidance$7 = "Aktualisieren und überprüfen Sie die CU-Diagnose, wenn sie sich wiederholt.";
var cuOperationFailed$7 = "Der CU-Vorgang ist fehlgeschlagen.";
var current$7 = "AKTUELL";
var details$7 = "Technische Details";
var detected$7 = "Steuerung bereit";
var diagnosticCode$7 = "Diagnosecode";
var disableHighPoints$7 = "Punkte >2000 MHz deaktivieren";
var disableService$7 = "Dienst deaktivieren";
var disableServiceHint$7 = "Stoppt den Governor {name} und entfernt ihn aus dem Bootvorgang. Die GPU behält die Takte des Treibers, bis wieder ein Governor läuft.";
var disabled$7 = "Deaktiviert";
var editProfile$7 = "Profil bearbeiten";
var elapsed$7 = "Vergangen";
var enableHighPoints$7 = "Punkte >2000 MHz aktivieren";
var enableService$7 = "Dienst aktivieren";
var enableServiceHint$7 = "Startet den Governor {name} jetzt und bei jedem Booten. Es kann immer nur ein GPU-Governor laufen.";
var enabled$7 = "Aktiviert";
var error$7 = "Die Änderung konnte nicht verifiziert werden";
var estimated$7 = "geschätzt";
var external$7 = "Topologie außerhalb des Schnellzugriffs geändert.";
var fan$7 = "VENTILATOR";
var fanBalanced$7 = "Ausgewogen";
var fanBoost$7 = "Verstärkt";
var fanCause$7 = "Der NCT-Treiber, die hwmon-Route, der PWM-Kanal oder das Schreib-Rücklesen sind nicht verfügbar.";
var fanGuidance$7 = "Setzen Sie den Kanal wieder auf „Automatisch“ und versuchen Sie es erneut.";
var fanOperationFailed$7 = "Der Lüfterbetrieb ist fehlgeschlagen.";
var fanPresets$7 = "Voreinstellungen";
var fanPresetsHint$7 = "Jede Voreinstellung setzt die aktiven Systemlüfter gemeinsam, nie PWM2 oder einen als Pumpe markierten Anschluss. Drehzahlen beginnen bei 20 %.";
var fanQuiet$7 = "Leise";
var fanRpmObserved$7 = "RPMbeobachtet";
var fanUnverified$7 = "Verkabelung nicht überprüft";
var fanWiring$7 = "PWM 2 ist der Standardkanal; Überprüfen Sie die Pumpen-/Lüfterverkabelung, bevor Sie eine manuelle Geschwindigkeit anwenden.";
var fans$7 = "Lüfter";
var gameCpuNote$7 = "Die CPU behält ihre aktuelle Einstellung: Ihr Overclocking gilt erst nach einem Stresstest als verlässlich, der nicht bei jedem Spielstart laufen kann.";
var gameNoProfile$7 = "Kein Profil: läuft mit den aktuellen Einstellungen";
var gameNotRunning$7 = "Starte ein Spiel, um ihm ein eigenes GPU- und Lüfterprofil zuzuweisen.";
var gameProfileActive$7 = "AKTIV";
var gameProfileApplied$7 = "Spielprofil angewendet";
var gameProfileNotApplied$7 = "Spielprofil nicht angewendet";
var gameProfileRestored$7 = "Die vorherigen Einstellungen sind zurück";
var gameProfileSave$7 = "Für dieses Spiel speichern";
var gamesEmpty$7 = "Noch keine Spiele gespeichert.";
var gddr6Unavailable$7 = "Nicht erkannt · wende zuerst den SMU-Patch im Desktop-Modus an.";
var governor$7 = "Governor";
var governorConflict$7 = "Cyan und Oberon sind beide aktiv. Stoppen Sie einen im Desktop-Modus.";
var governorMissing$7 = "Aktivieren Sie Cyan oder Oberon im Desktop-Modus.";
var governorService$7 = "Governor-Dienst";
var gpuAction$7 = "Aktualisieren Sie den GPU-Status und überprüfen Sie den aktiven Gouverneur im Desktop-Modus.";
var gpuBusyCause$7 = "Die GPU befindet sich nicht im Ruhezustand, der für diese Oberon-Änderung erforderlich ist.";
var gpuBusyGuidance$7 = "Warten Sie, bis die GPU wieder auf 1000 MHz zurückkehrt, und versuchen Sie es dann erneut.";
var gpuCause$7 = "Der aktive Gouverneur oder der Live-Hardwarestatus haben die angeforderte Änderung nicht überprüft.";
var gpuDbusAction$7 = "Lassen Sie im Desktop-Modus einen Regler aktiv und warten Sie, bis für D-Bus Verbunden angezeigt wird.";
var gpuDbusCause$7 = "Cyan ist gestoppt, startet noch, ist falsch konfiguriert oder steht in Konflikt mit Oberon.";
var gpuDbusFailed$7 = "Die GPU-Governor-Steuerelemente sind nicht bereit.";
var gpuLive$7 = "Live-GPU";
var gpuOperationFailed$7 = "Der GPU-Vorgang ist fehlgeschlagen.";
var gpuRangeAction$7 = "Aktualisieren Sie und wählen Sie eines der aktuell angezeigten GPU-Profile oder sicheren Punkte aus.";
var gpuRangeCause$7 = "Der angeforderte Punkt liegt außerhalb der vom aktiven Gouverneur gemeldeten sicheren Tabelle.";
var gpuRangeFailed$7 = "Der ausgewählte GPU-Bereich wird derzeit nicht unterstützt.";
var gpuVoltage$7 = "Spannung";
var helperAction$7 = "Installieren Sie das BC250 Control Center im Desktop-Modus neu und reparieren Sie den Schnellzugriff.";
var helperCause$7 = "Der Helfer fehlt, hat den falschen Root-Besitz oder kann von einem anderen Benutzer geändert werden.";
var helperFailed$7 = "Der geschützte BC250-Helper fehlt oder ist unsicher.";
var hide$7 = "Details ausblenden";
var highFrequencyCyanOnly$7 = "Nur verfügbar, wenn der Cyan-Governor aktiv ist.";
var highFrequencyPoints$7 = "TOML-Safe-Points über 2000 MHz";
var highFrequencyPointsHint$7 = "Experimentell. Stabilität nicht garantiert, kann Bildschirm oder System zum Absturz bringen. Dies bearbeitet nur die TOML-Datei; der aktive GPU-Bereich wird nicht geändert.";
var unlockFrequencies$7 = "Frequenzen freischalten";
var inputVoltage$7 = "Eingang";
var install$7 = "Dienst installieren";
var installExactProfile$7 = "Es wird nur das genaue Profil installiert, das während dieses Startvorgangs angewendet und überprüft wurde.";
var keep$7 = "Ziel behalten";
var layoutGrid$7 = "Raster";
var layoutList$7 = "Liste";
var likelyCause$7 = "Wahrscheinliche Ursache";
var liveRoutingUnchanged$7 = "Das Live-Routing ändert sich nicht.";
var loadingCpu$7 = "CPU-Helfer und Telemetrie werden gelesen…";
var loadingGpu$7 = "GPU-Status wird gelesen…";
var loadingTopology$7 = "WGP-Topologie wird gelesen…";
var manualApplyWarning$7 = "Wie am Desktop unter Last getestet: 100-MHz-Schritte bis zur erkannten Frequenz mit fester Skala (ca. 1–2 Min.). Scheitert ein Schritt, wird das erkannte Profil wiederhergestellt. Temperatur beobachten, bevor der Dienst installiert wird.";
var memory$7 = "SPEICHER";
var memoryAndVideo$7 = "Speicher & Video";
var mode$7 = "Modus";
var monitoring$7 = "Überwachung";
var more$7 = "Mehr Frequenzen";
var next$7 = "Nächster Schritt";
var no$7 = "Nein";
var oberonBusy$7 = "Warten Sie, bis die GPU wieder auf 1000 MHz zurückkehrt";
var oberonIdle$7 = "Nur Leerlaufwechsel";
var oberonReady$7 = "Bereit zur Veränderung";
var operationInProgress$7 = "Ein Vorgang läuft; der GPU/CU-Status kehrt nach Abschluss zurück.";
var pending$7 = "ausstehend";
var perGameProfiles$7 = "Profile pro Spiel";
var persistent$7 = "Dauerhaft";
var personalization$7 = "Personalisierung";
var power$7 = "STROM";
var profileBalanced$7 = "Ausgewogen";
var profileBenchmark$7 = "Benchmark";
var profileGaming$7 = "Spielen";
var profileRecovery$7 = "Erholung";
var protocolAction$7 = "Reparieren Sie den Schnellzugriff im Desktop-Modus und starten Sie dann den Decky Loader neu.";
var protocolCause$7 = "Nur ein Teil des BC250 Control Centers wurde aktualisiert, oder Decky ließ einen älteren Plugin-Prozess weiterlaufen.";
var protocolFailed$7 = "Quick Access und sein Helfer sind unterschiedliche Versionen.";
var ramTotal$7 = "RAM gesamt";
var ramUsed$7 = "RAM belegt";
var readOnly$7 = "schreibgeschützt";
var refreshInterval$7 = "Aktualisierungsintervall";
var refreshIntervalHint$7 = "Legt fest, wie oft der Überwachungstab und die GDDR6-Sensoren aktualisiert werden. Die Geschwindigkeit beim Anwenden einer Änderung wird dadurch nicht beeinflusst.";
var remove$7 = "Dienst entfernen";
var removeGame$7 = "Entfernen";
var restore$7 = "Live-Status wiederherstellen";
var retryGuidance$7 = "Warten Sie einige Sekunden und versuchen Sie es erneut.";
var runAutomaticFirst$7 = "Führen Sie zuerst die automatische Skalierung durch";
var safeCuMinimum$7 = "Der Schnellzugriff hält mindestens 24 CU sicher.";
var safeRange$7 = "validierter Bereich";
var save$7 = "Auswahl speichern";
var savedGames$7 = "Gespeicherte Spiele";
var sensorLayout$7 = "Sensor-Layout";
var serviceNotInstalled$7 = "Kein Governor-Dienst installiert. Richten Sie einen im Desktop-Modus ein.";
var serviceRemovedBootProfile$7 = "Der Dienst wird entfernt; Das erkannte Profil bleibt während dieses Startvorgangs verfügbar.";
var serviceRunningBoot$7 = "Läuft · startet beim Booten";
var serviceRunningNoBoot$7 = "Läuft · beim Booten nicht aktiviert";
var serviceStopped$7 = "Gestoppt · beim Booten deaktiviert";
var serviceStoppedBoot$7 = "Gestoppt · beim Booten aktiviert";
var settingsTab$7 = "Einstellungen";
var snapshotWarning$7 = "Der freigegebene CU-Snapshot konnte nicht aktualisiert werden. Aktualisieren Sie, bevor Sie eine weitere CU-Änderung vornehmen.";
var speed$7 = "PWM-Geschwindigkeit";
var stale$7 = "Daten sind veraltet";
var storage$7 = "SPEICHER";
var storageTotal$7 = "Gesamt";
var storageUsed$7 = "Belegt";
var stressMissing$7 = "Die von bc250-detect geforderte Stressabhängigkeit fehlt.";
var success$7 = "Änderung bestätigt";
var swapTotal$7 = "Swap gesamt";
var swapUsed$7 = "Swap belegt";
var target$7 = "CU-Ziel";
var timeoutAction$7 = "Überprüfen Sie den Desktop-Modus auf einen laufenden Prozess oder Dienstfehler, bevor Sie es erneut versuchen.";
var timeoutCause$7 = "Ein Hilfsprogramm, ein Dienst, ein Hardware-Rücklesetool oder ein externes Toolkit reagiert nicht mehr.";
var timeoutFailed$7 = "Der Vorgang hat sein Sicherheitszeitlimit überschritten.";
var topologyUnavailable$7 = "WGP-Topologie nicht verfügbar.";
var totalPower$7 = "Gesamtleistung";
var ttmLimit$7 = "TTM-Limit";
var unavailable$7 = "nicht verfügbar";
var unchanged$7 = "Unverändert";
var unknownCause$7 = "Quick Access hat einen Fehler erhalten, der noch nicht mit einer bekannten Komponente übereinstimmt.";
var usage$7 = "Auslastung";
var voltageApplyPoints$7 = "Punkte anwenden";
var voltageConfirm$7 = "Der Cyan-Governor startet neu, um die neue Kurve zu lesen; danach wird dein aktueller Frequenzbereich wiederhergestellt. Prüfe die Stabilität, bevor du dich darauf verlässt.";
var voltageCustom$7 = "Eigene";
var voltageDiscard$7 = "Verwerfen";
var voltageGovernor$7 = "Governor";
var voltageHint$7 = "Erhöht die Spannung nur für die Punkte ab 2000 MHz. Darunter lässt sich ein Punkt in 5-mV-Schritten anpassen; der Governor-Wert ist die Untergrenze.";
var voltageLab$7 = "Spannungslabor";
var voltageNeedsCyan$7 = "Starte den Cyan-Governor, um seine Spannungskurve zu ändern.";
var vramApply$7 = "VRAM anwenden";
var vramApplyDescription$7 = "Schreibt die VRAM-Zuweisung direkt in den CMOS. Taktfrequenz und Speicher-Timings bleiben unverändert.";
var vramCurrentSize$7 = "Aktuelle Größe";
var vramPartition$7 = "VRAM-AUFTEILUNG";
var vramPending$7 = "Änderung ausstehend";
var vramRebootRequired$7 = "Wird erst nach dem nächsten Neustart wirksam.";
var vramUnavailable$7 = "VRAM-Aufteilung ist auf diesem System nicht verfügbar.";
var vrmUnavailable$7 = "Nicht erkannt · siehe Anleitung für den Stromsensor.";
var yes$7 = "Ja";
var serviceStarting$7 = "Startet oder scheitert beim Start · neuer Versuch";
var governorStopped$7 = "Der Governor-Dienst läuft nicht. Unten „Dienst aktivieren“ verwenden.";
var governorUnresponsive$7 = "Cyan antwortet nicht (die Auslastungsmessung \"process\" blockiert ihn bei laufendem Spiel). Bereichssteuerungen schlagen fehl, bis er antwortet; Auslastungsmessung auf busy-flag stellen.";
var compatStaged$7 = "Cyan läuft nicht: Die Änderung wird gespeichert und Cyan damit neu gestartet (falls aktiviert) oder beim nächsten Start verwendet.";
var cpuPresetBoardAverage$7 = "Board-Durchschnitt";
var cpuPresetMidPoint$7 = "Mittelwert";
var cpuPresetSafeMaximum$7 = "Sicheres Maximum";
var cuKernelManaged$7 = "Der BC-250-Kernel verwaltet die Compute Units (bc250_cc_write_mode=3) und hat beim Start alle freigeschaltet. Dieser Tab ist schreibgeschützt; schalte die Kernel-CU-Freischaltung im Desktop-Modus ab, um das Routing zu ändern.";
var cpuMonitorApplying$7 = "Bitte warten: Der CPU-Overclock auf {target} MHz wird angewendet und unter Last getestet. Behalte die Temperaturen im Blick.";
var cpuCoreLabel$7 = "Kern";
var cpuCoreLocked$7 = "Gesperrt";
var cpuCoresSummary$7 = "{active}/{total} Kerne · {threads} Threads";
var cpuNow$7 = "Aktueller Takt";
var cpuTemperature$7 = "Temperatur";
var cpuOcTitle$7 = "Übertaktung";
var cpuEstimatedVid$7 = "Geschätzte VID";
var cpuOnBoot$7 = "Beim Start angewendet";
var cpuModeBoot$7 = "Startdienst";
var cpuThermalLimit$7 = "Temperaturgrenze";
var gpuDetails$7 = "Details";
var gpuActiveRange$7 = "Aktiver Bereich";
var gpuValidatedRange$7 = "Geprüfter Bereich";
var gpuMemoryClock$7 = "Speichertakt";
var gpuSocClock$7 = "SoC-Takt";
var gpuFabricClock$7 = "Fabric-Takt";
var gddr6Monitoring$7 = "GDDR6-Überwachung";
var gddr6MonitoringHint$7 = "Liest über die SMU die Temperatur jedes Speicherchips, solange sie an ist, höchstens 10 Minuten; danach schaltet sie sich selbst ab, wie in der Desktop-App. Die SMU teilen sich GPU-Governor und CPU-Overclock.";
var gddr6Off$7 = "Überwachung aus";
var gddr6LiveButton$7 = "Live überwachen";
var gddr6LiveLeft$7 = "Live · noch {minutes} Min";
var gddr6PatchButton$7 = "GDDR6-Patch anwenden (dieser Start)";
var gddr6PatchTitle$7 = "GDDR6-Temperaturpatch anwenden?";
var gddr6PatchConfirm$7 = "Schreibt den geprüften bc250-memory-temperature-Patch in die SMU, damit die Speichertemperaturen bis zum nächsten Neustart lesbar sind. Er ist per Reverse Engineering entstanden und laut seinem Autor nicht vollständig verifiziert: ein falscher Zustand könnte den GDDR6-Verkehr stören und Instabilität oder einen Absturz verursachen. Nur für Firmware P3.0; wartet, wenn der GPU-Governor startet.";
var gddr6PatchOk$7 = "Patch anwenden";
var gddr6PatchInactive$7 = "Der GDDR6-Patch ist in diesem Start nicht angewendet.";
var gddr6Patching$7 = "GDDR6-Patch wird angewendet…";
var memoryMonitoring$7 = "Speicherüberwachung";
var ttmTitle$7 = "GPU-SPEICHERLIMIT";
var ttmHelp$7 = "Wie viel Systemspeicher die GPU zusätzlich zum VRAM nutzen darf (GTT). Spiele, denen der VRAM ausgeht, weichen dorthin aus.";
var ttmNow$7 = "GTT jetzt";
var ttmNextBoot$7 = "Nächster Start";
var ttmKernelDefault$7 = "Kernel-Standard";
var ttmSetElsewhereShort$7 = "anderswo gesetzt";
var ttmSetElsewhere$7 = "Dieses Limit wurde außerhalb von Control Center gesetzt und bleibt unverändert.";
var ttmReading$7 = "GPU-Speicherlimit wird gelesen…";
var ttmUnavailable$7 = "Auf diesem System lässt sich das GPU-Speicherlimit nicht setzen.";
var ttmApply$7 = "Limit anwenden";
var ttmApplyDescription$7 = "Wird als Kernel-Bootargument gespeichert, dasselbe, das die Desktop-App nutzt. Unter Bazzite schreibt rpm-ostree ein neues Deployment, das kann eine Minute dauern.";
var ttmGttOverride$7 = "amdgpu.gttsize={value} ist gesetzt und überschreibt dieses Limit; zuerst entfernen.";
var ttmLegacy$7 = "Eine ältere Control-Center-Version setzt bei jedem Start ein Limit; einmal anwenden oder zurücksetzen, um es ins Bootargument zu übernehmen.";
var ttmVramPending$7 = "Eine neue VRAM-Größe wartet: Beim nächsten Start bleiben {size} Systemspeicher, größere Limits werden daher nicht angeboten.";
var vramTtmConflict$7 = "Das für den nächsten Start gesetzte GPU-Speicherlimit ({limit}) ist größer als die {size} Systemspeicher, die diese VRAM-Größe übrig lässt. Danach das Limit senken.";
var ttmFailed$7 = "Das GPU-Speicherlimit konnte nicht geändert werden.";
var ttmCause$7 = "Dieses System kann das Bootargument nicht behalten, ein anderes Werkzeug hat das Limit bereits gesetzt, oder der Bootloader bzw. rpm-ostree hat die Änderung abgelehnt.";
var ttmAction$7 = "Den Grund unter GPU-Speicherlimit lesen und erneut versuchen, sobald Bootloader oder rpm-ostree frei sind.";
var gpuResets$7 = "GPU-Resets";
var gpuResetsNone$7 = "Keine seit dem Start";
var gpuResetsHint$7 = "Das Kernel-Protokoll zeigt, dass die GPU seit dem Start hing. Die Details stehen unter GPU › Details.";
var privilegeFailed$7 = "Der Schnellzugriff läuft nicht mit Root-Rechten.";
var privilegeAction$7 = "Starten Sie Decky Loader neu; wiederholt es sich, installieren Sie den Schnellzugriff im Desktop-Modus neu.";
var contextFailed$7 = "Dieses System kann den Schnellzugriff nicht ausführen.";
var contextAction$7 = "Verwenden Sie auf diesem System das BC250 Control Center im Desktop-Modus.";
var hardwareFailed$7 = "Die BC-250-Hardware wurde nicht erkannt.";
var hardwareAction$7 = "Starten Sie mit dem BC250-Kernel neu und prüfen Sie, ob die GPU (1002:13fe) aufgeführt ist.";
var requestFailed$7 = "Das Panel hat einen Wert angefordert, der nicht angeboten wird.";
var requestAction$7 = "Schließen und öffnen Sie den Schnellzugriff erneut und wählen Sie einen der angezeigten Werte.";
var internalFailed$7 = "Der Helfer wurde unerwartet beendet.";
var internalAction$7 = "Versuchen Sie es einmal erneut; wiederholt es sich, kopieren Sie die Details für den Support.";
var backendFailed$7 = "Das Plugin-Backend hatte einen unerwarteten Fehler.";
var noResponseFailed$7 = "Das Plugin-Backend hat nicht geantwortet.";
var noResponseAction$7 = "Schließen und öffnen Sie den Schnellzugriff erneut; wiederholt es sich, starten Sie Decky Loader neu.";
var gpuServiceFailed$7 = "Der Dienst des GPU-Governors hat sich nicht geändert.";
var gpuServiceAction$7 = "Lassen Sie im Desktop-Modus nur einen Governor aktiviert und prüfen Sie den Status seines Dienstes.";
var gpuConflictFailed$7 = "Cyan und Oberon sind gleichzeitig aktiv.";
var gpuVerifyFailed$7 = "Die GPU hat die Änderung nicht bestätigt.";
var gpuVoltageFailed$7 = "Die Spannungskurve der GPU wurde nicht geändert.";
var gpuBusyFailed$7 = "Die GPU ist nicht im Leerlauf.";
var cuKernelFailed$7 = "Der Kernel verwaltet die Compute Units.";
var cuKernelAction$7 = "Schalten Sie die Kernel-CU-Freischaltung im Desktop-Modus aus, um das Routing hier zu ändern.";
var fanExternalFailed$7 = "Der Lüfter ist an ein anderes Programm übergeben.";
var fanExternalAction$7 = "Holen Sie sich zuerst auf der Lüfter-Seite des Desktops die Kontrolle zurück.";
var cpuServiceFailed$7 = "Der CPU-Startdienst hat sich nicht geändert.";
var cpuServiceAction$7 = "Installieren Sie ihn erst, nachdem das genaue Profil in diesem Start seinen Live-Test bestanden hat.";
var vramFailed$7 = "Die VRAM-Größe konnte nicht geändert werden.";
var vramAction$7 = "Wählen Sie eine der angebotenen Größen; wiederholt es sich, wenden Sie sie im Desktop-Modus an.";
var gddr6Failed$7 = "Der GDDR6-Temperaturpatch wurde nicht angewendet.";
var gddr6Action$7 = "Er benötigt P3.0-Firmware und einen GPU-Governor, der fertig gestartet ist.";
var gameProfilesFailed$7 = "Das spielbezogene Profil wurde nicht gespeichert.";
var gameProfilesAction$7 = "Entfernen Sie ein Spiel, das Sie nicht mehr spielen, und speichern Sie erneut.";
var desktopCode$7 = "Desktop-Code";
var exitStatus$7 = "Exit-Status";
var copyDetails$7 = "Details kopieren";
var copied$7 = "Details kopiert";
var copyFailed$7 = "Kopieren ist hier nicht verfügbar";
var pythonAction$7 = "Der Helfer benötigt Python 3.11 oder neuer; aktualisieren Sie das System und installieren Sie im Desktop-Modus neu.";
var fanModeFirmware$7 = "BIOS";
var fanModeFixed$7 = "Fest";
var fanModeCurve$7 = "Kurve";
var fanModeMix$7 = "Mischung";
var fanPump$7 = "Pumpe";
var fanStopped$7 = "Lüfter steht";
var fanServiceDrives$7 = "Der Lüfterdienst des Desktops steuert diesen Anschluss. Eine hier gesetzte Drehzahl pausiert ihn, bis du ihn fortsetzt.";
var fanPumpFloor$7 = "Dieser Anschluss treibt eine Pumpe: sie läuft nie unter 30 %.";
var fanResume$7 = "Lüfterdienst fortsetzen";
var sleepTab$7 = "Ruhezustand";
var sleepTitle$7 = "NATIVER ENERGIESPARMODUS";
var sleepStatus$7 = "BEREITSCHAFT BEIM SYSTEMSTART";
var sleepMode$7 = "MODUS DER STANDBY-TASTE";
var sleepPowerOff$7 = "VERHALTEN BEIM AUSSCHALTEN";
var sleepHibernateDisk$7 = "AUSSCHALTEN NACH S4-RUHEZUSTAND";
var sleepActions$7 = "SCHNELLAKTIONEN";
var sleepNotInstalled$7 = "bc250-native-sleep ist nicht installiert";
var sleepInstallHint$7 = "Installiere es über BC250 Control Center → Zusätzliche Einstellungen → Kompatibilität → System.";
var sleepLoading$7 = "bc250-native-sleep wird geprüft…";
var sleepModeS3$7 = "S3";
var sleepModeS4$7 = "S4";
var sleepModePause$7 = "Pause";
var sleepDescS3$7 = "ACPI S3 (~10 W): in unter 1 s in Standby, in etwa 6–15 s wieder wach. Spiel und Sitzung bleiben erhalten.";
var sleepDescS4$7 = "S4-Ruhezustand (~5,5 W): speichert den RAM auf dem Laufwerk und schaltet das Gerät aus. Alle freigeschalteten Kerne bleiben erhalten.";
var sleepDescPause$7 = "Schnellpause: hält das Spiel an (SIGSTOP), schaltet den Ton stumm, versetzt den Fernseher in Standby und drosselt die Lüfter (Temperaturschutz bei 65 °C). Sofort fortsetzen, alle Kerne bleiben verfügbar.";
var sleepUnlockedWarn$7 = "Bei 8 freigeschalteten Kernen: Nach dem Aufwachen aus S3 sind bis zum Neustart nur 6 verfügbar. S4 oder Schnellpause behalten alle 8.";
var sleepShutdownDefault$7 = "Normal";
var sleepShutdownWake$7 = "Aufwecken per USB";
var sleepShutdownDefaultDesc$7 = "Normales Ausschalten (S5) mit deaktiviertem Aufwecken per GPE, um unbeabsichtigtes Einschalten zu verhindern.";
var sleepShutdownWakeDesc$7 = "Verwendet S4 mit zram (~5 W). Ein kabelgebundenes Gamepad oder ein 2,4-GHz-Empfänger an einem blauen USB-3.0-Anschluss kann das Board einschalten.";
var sleepDiskPlatform$7 = "Plattform";
var sleepDiskShutdown$7 = "Ausschalten";
var sleepDiskDesc$7 = "Wähle „Ausschalten“, wenn Lüfter oder LEDs nach dem Ruhezustand im Modus „Plattform“ (ACPI) eingeschaltet bleiben.";
var sleepNow$7 = "Jetzt in Standby";
var sleepHibernateNow$7 = "Ruhezustand (S4)";
var sleepPauseNow$7 = "Schnellpause";
var sleepResumeNow$7 = "Pause beenden";
var sleepReady$7 = "Bereit";
var sleepOff$7 = "Aus";
var sleepThreads$7 = "CPU-Threads";
var sleepModule$7 = "Modul bc250_pm";
var de = {
	sleepDiskStorage: sleepDiskStorage$7,
	sleepEightCores: sleepEightCores$7,
	sleepInstant: sleepInstant$7,
	sleepHibernateStatus: sleepHibernateStatus$7,
	waitingForSample: waitingForSample$7,
	accentBlue: accentBlue$7,
	accentColor: accentColor$7,
	accentCyan: accentCyan$7,
	accentGreen: accentGreen$7,
	accentOrange: accentOrange$7,
	accentPurple: accentPurple$7,
	accentWhite: accentWhite$7,
	aceHint: aceHint$7,
	aceInUse: aceInUse$7,
	aceMeasuring: aceMeasuring$7,
	advanced: advanced$7,
	allSensors: allSensors$7,
	apply: apply$7,
	applyAutomatically: applyAutomatically$7,
	applyChanges: applyChanges$7,
	assignProfile: assignProfile$7,
	automatic: automatic$7,
	automaticApplyWarning: automaticApplyWarning$7,
	board: board$7,
	boardSetup: boardSetup$7,
	busyAction: busyAction$7,
	busyCause: busyCause$7,
	busyFailed: busyFailed$7,
	cancel: cancel$7,
	channel: channel$7,
	close: close$7,
	compatApply: compatApply$7,
	compatConfirm: compatConfirm$7,
	compatFixFrequency: compatFixFrequency$7,
	compatFixMetrics: compatFixMetrics$7,
	compatHint: compatHint$7,
	compatNeedsCyan: compatNeedsCyan$7,
	compatProcessWarning: compatProcessWarning$7,
	compatSetMethod: compatSetMethod$7,
	compatTitle: compatTitle$7,
	compatTemperature: compatTemperature$7,
	compatUsage: compatUsage$7,
	compute: compute$7,
	controller: controller$7,
	cpuApplyAuto: cpuApplyAuto$7,
	cpuApplyManual: cpuApplyManual$7,
	cpuApplying: cpuApplying$7,
	cpuCause: cpuCause$7,
	cpuDetectHelp: cpuDetectHelp$7,
	cpuDetected: cpuDetected$7,
	cpuFrequency: cpuFrequency$7,
	cpuGuidance: cpuGuidance$7,
	cpuHelperUnavailable: cpuHelperUnavailable$7,
	cpuLiveClock: cpuLiveClock$7,
	cpuManual: cpuManual$7,
	cpuManualHelp: cpuManualHelp$7,
	cpuNeedsDetection: cpuNeedsDetection$7,
	cpuOperationFailed: cpuOperationFailed$7,
	cpuPleaseWait: cpuPleaseWait$7,
	cpuScale: cpuScale$7,
	cpuStatusUnavailable: cpuStatusUnavailable$7,
	cpuTarget: cpuTarget$7,
	cpuTrial: cpuTrial$7,
	cpuVerifyAction: cpuVerifyAction$7,
	cpuVerifyCause: cpuVerifyCause$7,
	cpuVerifyFailed: cpuVerifyFailed$7,
	cpuVidCeiling: cpuVidCeiling$7,
	cpuVoltage: cpuVoltage$7,
	cuBackendAction: cuBackendAction$7,
	cuBackendCause: cuBackendCause$7,
	cuBackendFailed: cuBackendFailed$7,
	cuCause: cuCause$7,
	cuGuidance: cuGuidance$7,
	cuOperationFailed: cuOperationFailed$7,
	current: current$7,
	details: details$7,
	detected: detected$7,
	diagnosticCode: diagnosticCode$7,
	disableHighPoints: disableHighPoints$7,
	disableService: disableService$7,
	disableServiceHint: disableServiceHint$7,
	disabled: disabled$7,
	editProfile: editProfile$7,
	elapsed: elapsed$7,
	enableHighPoints: enableHighPoints$7,
	enableService: enableService$7,
	enableServiceHint: enableServiceHint$7,
	enabled: enabled$7,
	error: error$7,
	estimated: estimated$7,
	external: external$7,
	fan: fan$7,
	fanBalanced: fanBalanced$7,
	fanBoost: fanBoost$7,
	fanCause: fanCause$7,
	fanGuidance: fanGuidance$7,
	fanOperationFailed: fanOperationFailed$7,
	fanPresets: fanPresets$7,
	fanPresetsHint: fanPresetsHint$7,
	fanQuiet: fanQuiet$7,
	fanRpmObserved: fanRpmObserved$7,
	fanUnverified: fanUnverified$7,
	fanWiring: fanWiring$7,
	fans: fans$7,
	gameCpuNote: gameCpuNote$7,
	gameNoProfile: gameNoProfile$7,
	gameNotRunning: gameNotRunning$7,
	gameProfileActive: gameProfileActive$7,
	gameProfileApplied: gameProfileApplied$7,
	gameProfileNotApplied: gameProfileNotApplied$7,
	gameProfileRestored: gameProfileRestored$7,
	gameProfileSave: gameProfileSave$7,
	gamesEmpty: gamesEmpty$7,
	gddr6Unavailable: gddr6Unavailable$7,
	governor: governor$7,
	governorConflict: governorConflict$7,
	governorMissing: governorMissing$7,
	governorService: governorService$7,
	gpuAction: gpuAction$7,
	gpuBusyCause: gpuBusyCause$7,
	gpuBusyGuidance: gpuBusyGuidance$7,
	gpuCause: gpuCause$7,
	gpuDbusAction: gpuDbusAction$7,
	gpuDbusCause: gpuDbusCause$7,
	gpuDbusFailed: gpuDbusFailed$7,
	gpuLive: gpuLive$7,
	gpuOperationFailed: gpuOperationFailed$7,
	gpuRangeAction: gpuRangeAction$7,
	gpuRangeCause: gpuRangeCause$7,
	gpuRangeFailed: gpuRangeFailed$7,
	gpuVoltage: gpuVoltage$7,
	helperAction: helperAction$7,
	helperCause: helperCause$7,
	helperFailed: helperFailed$7,
	hide: hide$7,
	highFrequencyCyanOnly: highFrequencyCyanOnly$7,
	highFrequencyPoints: highFrequencyPoints$7,
	highFrequencyPointsHint: highFrequencyPointsHint$7,
	unlockFrequencies: unlockFrequencies$7,
	inputVoltage: inputVoltage$7,
	install: install$7,
	installExactProfile: installExactProfile$7,
	keep: keep$7,
	layoutGrid: layoutGrid$7,
	layoutList: layoutList$7,
	likelyCause: likelyCause$7,
	liveRoutingUnchanged: liveRoutingUnchanged$7,
	loadingCpu: loadingCpu$7,
	loadingGpu: loadingGpu$7,
	loadingTopology: loadingTopology$7,
	manualApplyWarning: manualApplyWarning$7,
	memory: memory$7,
	memoryAndVideo: memoryAndVideo$7,
	mode: mode$7,
	monitoring: monitoring$7,
	more: more$7,
	next: next$7,
	no: no$7,
	oberonBusy: oberonBusy$7,
	oberonIdle: oberonIdle$7,
	oberonReady: oberonReady$7,
	operationInProgress: operationInProgress$7,
	pending: pending$7,
	perGameProfiles: perGameProfiles$7,
	persistent: persistent$7,
	personalization: personalization$7,
	power: power$7,
	profileBalanced: profileBalanced$7,
	profileBenchmark: profileBenchmark$7,
	profileGaming: profileGaming$7,
	profileRecovery: profileRecovery$7,
	protocolAction: protocolAction$7,
	protocolCause: protocolCause$7,
	protocolFailed: protocolFailed$7,
	ramTotal: ramTotal$7,
	ramUsed: ramUsed$7,
	readOnly: readOnly$7,
	refreshInterval: refreshInterval$7,
	refreshIntervalHint: refreshIntervalHint$7,
	remove: remove$7,
	removeGame: removeGame$7,
	restore: restore$7,
	retryGuidance: retryGuidance$7,
	runAutomaticFirst: runAutomaticFirst$7,
	safeCuMinimum: safeCuMinimum$7,
	safeRange: safeRange$7,
	save: save$7,
	savedGames: savedGames$7,
	sensorLayout: sensorLayout$7,
	serviceNotInstalled: serviceNotInstalled$7,
	serviceRemovedBootProfile: serviceRemovedBootProfile$7,
	serviceRunningBoot: serviceRunningBoot$7,
	serviceRunningNoBoot: serviceRunningNoBoot$7,
	serviceStopped: serviceStopped$7,
	serviceStoppedBoot: serviceStoppedBoot$7,
	settingsTab: settingsTab$7,
	snapshotWarning: snapshotWarning$7,
	speed: speed$7,
	stale: stale$7,
	storage: storage$7,
	storageTotal: storageTotal$7,
	storageUsed: storageUsed$7,
	stressMissing: stressMissing$7,
	success: success$7,
	swapTotal: swapTotal$7,
	swapUsed: swapUsed$7,
	target: target$7,
	timeoutAction: timeoutAction$7,
	timeoutCause: timeoutCause$7,
	timeoutFailed: timeoutFailed$7,
	topologyUnavailable: topologyUnavailable$7,
	totalPower: totalPower$7,
	ttmLimit: ttmLimit$7,
	unavailable: unavailable$7,
	unchanged: unchanged$7,
	unknownCause: unknownCause$7,
	usage: usage$7,
	voltageApplyPoints: voltageApplyPoints$7,
	voltageConfirm: voltageConfirm$7,
	voltageCustom: voltageCustom$7,
	voltageDiscard: voltageDiscard$7,
	voltageGovernor: voltageGovernor$7,
	voltageHint: voltageHint$7,
	voltageLab: voltageLab$7,
	voltageNeedsCyan: voltageNeedsCyan$7,
	vramApply: vramApply$7,
	vramApplyDescription: vramApplyDescription$7,
	vramCurrentSize: vramCurrentSize$7,
	vramPartition: vramPartition$7,
	vramPending: vramPending$7,
	vramRebootRequired: vramRebootRequired$7,
	vramUnavailable: vramUnavailable$7,
	vrmUnavailable: vrmUnavailable$7,
	yes: yes$7,
	serviceStarting: serviceStarting$7,
	governorStopped: governorStopped$7,
	governorUnresponsive: governorUnresponsive$7,
	compatStaged: compatStaged$7,
	cpuPresetBoardAverage: cpuPresetBoardAverage$7,
	cpuPresetMidPoint: cpuPresetMidPoint$7,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$7,
	cuKernelManaged: cuKernelManaged$7,
	cpuMonitorApplying: cpuMonitorApplying$7,
	cpuCoreLabel: cpuCoreLabel$7,
	cpuCoreLocked: cpuCoreLocked$7,
	cpuCoresSummary: cpuCoresSummary$7,
	cpuNow: cpuNow$7,
	cpuTemperature: cpuTemperature$7,
	cpuOcTitle: cpuOcTitle$7,
	cpuEstimatedVid: cpuEstimatedVid$7,
	cpuOnBoot: cpuOnBoot$7,
	cpuModeBoot: cpuModeBoot$7,
	cpuThermalLimit: cpuThermalLimit$7,
	gpuDetails: gpuDetails$7,
	gpuActiveRange: gpuActiveRange$7,
	gpuValidatedRange: gpuValidatedRange$7,
	gpuMemoryClock: gpuMemoryClock$7,
	gpuSocClock: gpuSocClock$7,
	gpuFabricClock: gpuFabricClock$7,
	gddr6Monitoring: gddr6Monitoring$7,
	gddr6MonitoringHint: gddr6MonitoringHint$7,
	gddr6Off: gddr6Off$7,
	gddr6LiveButton: gddr6LiveButton$7,
	gddr6LiveLeft: gddr6LiveLeft$7,
	gddr6PatchButton: gddr6PatchButton$7,
	gddr6PatchTitle: gddr6PatchTitle$7,
	gddr6PatchConfirm: gddr6PatchConfirm$7,
	gddr6PatchOk: gddr6PatchOk$7,
	gddr6PatchInactive: gddr6PatchInactive$7,
	gddr6Patching: gddr6Patching$7,
	memoryMonitoring: memoryMonitoring$7,
	ttmTitle: ttmTitle$7,
	ttmHelp: ttmHelp$7,
	ttmNow: ttmNow$7,
	ttmNextBoot: ttmNextBoot$7,
	ttmKernelDefault: ttmKernelDefault$7,
	ttmSetElsewhereShort: ttmSetElsewhereShort$7,
	ttmSetElsewhere: ttmSetElsewhere$7,
	ttmReading: ttmReading$7,
	ttmUnavailable: ttmUnavailable$7,
	ttmApply: ttmApply$7,
	ttmApplyDescription: ttmApplyDescription$7,
	ttmGttOverride: ttmGttOverride$7,
	ttmLegacy: ttmLegacy$7,
	ttmVramPending: ttmVramPending$7,
	vramTtmConflict: vramTtmConflict$7,
	ttmFailed: ttmFailed$7,
	ttmCause: ttmCause$7,
	ttmAction: ttmAction$7,
	gpuResets: gpuResets$7,
	gpuResetsNone: gpuResetsNone$7,
	gpuResetsHint: gpuResetsHint$7,
	privilegeFailed: privilegeFailed$7,
	privilegeAction: privilegeAction$7,
	contextFailed: contextFailed$7,
	contextAction: contextAction$7,
	hardwareFailed: hardwareFailed$7,
	hardwareAction: hardwareAction$7,
	requestFailed: requestFailed$7,
	requestAction: requestAction$7,
	internalFailed: internalFailed$7,
	internalAction: internalAction$7,
	backendFailed: backendFailed$7,
	noResponseFailed: noResponseFailed$7,
	noResponseAction: noResponseAction$7,
	gpuServiceFailed: gpuServiceFailed$7,
	gpuServiceAction: gpuServiceAction$7,
	gpuConflictFailed: gpuConflictFailed$7,
	gpuVerifyFailed: gpuVerifyFailed$7,
	gpuVoltageFailed: gpuVoltageFailed$7,
	gpuBusyFailed: gpuBusyFailed$7,
	cuKernelFailed: cuKernelFailed$7,
	cuKernelAction: cuKernelAction$7,
	fanExternalFailed: fanExternalFailed$7,
	fanExternalAction: fanExternalAction$7,
	cpuServiceFailed: cpuServiceFailed$7,
	cpuServiceAction: cpuServiceAction$7,
	vramFailed: vramFailed$7,
	vramAction: vramAction$7,
	gddr6Failed: gddr6Failed$7,
	gddr6Action: gddr6Action$7,
	gameProfilesFailed: gameProfilesFailed$7,
	gameProfilesAction: gameProfilesAction$7,
	desktopCode: desktopCode$7,
	exitStatus: exitStatus$7,
	copyDetails: copyDetails$7,
	copied: copied$7,
	copyFailed: copyFailed$7,
	pythonAction: pythonAction$7,
	fanModeFirmware: fanModeFirmware$7,
	fanModeFixed: fanModeFixed$7,
	fanModeCurve: fanModeCurve$7,
	fanModeMix: fanModeMix$7,
	fanPump: fanPump$7,
	fanStopped: fanStopped$7,
	fanServiceDrives: fanServiceDrives$7,
	fanPumpFloor: fanPumpFloor$7,
	fanResume: fanResume$7,
	sleepTab: sleepTab$7,
	sleepTitle: sleepTitle$7,
	sleepStatus: sleepStatus$7,
	sleepMode: sleepMode$7,
	sleepPowerOff: sleepPowerOff$7,
	sleepHibernateDisk: sleepHibernateDisk$7,
	sleepActions: sleepActions$7,
	sleepNotInstalled: sleepNotInstalled$7,
	sleepInstallHint: sleepInstallHint$7,
	sleepLoading: sleepLoading$7,
	sleepModeS3: sleepModeS3$7,
	sleepModeS4: sleepModeS4$7,
	sleepModePause: sleepModePause$7,
	sleepDescS3: sleepDescS3$7,
	sleepDescS4: sleepDescS4$7,
	sleepDescPause: sleepDescPause$7,
	sleepUnlockedWarn: sleepUnlockedWarn$7,
	sleepShutdownDefault: sleepShutdownDefault$7,
	sleepShutdownWake: sleepShutdownWake$7,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$7,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$7,
	sleepDiskPlatform: sleepDiskPlatform$7,
	sleepDiskShutdown: sleepDiskShutdown$7,
	sleepDiskDesc: sleepDiskDesc$7,
	sleepNow: sleepNow$7,
	sleepHibernateNow: sleepHibernateNow$7,
	sleepPauseNow: sleepPauseNow$7,
	sleepResumeNow: sleepResumeNow$7,
	sleepReady: sleepReady$7,
	sleepOff: sleepOff$7,
	sleepThreads: sleepThreads$7,
	sleepModule: sleepModule$7
};

var sleepDiskStorage$6 = "To disk";
var sleepEightCores$6 = "8 cores";
var sleepInstant$6 = "Instant";
var sleepHibernateStatus$6 = "S4 hibernation";
var waitingForSample$6 = "Waiting for sample";
var accentBlue$6 = "Blue";
var accentColor$6 = "Accent color";
var accentCyan$6 = "Cyan";
var accentGreen$6 = "Green";
var accentOrange$6 = "Orange";
var accentPurple$6 = "Purple";
var accentWhite$6 = "White";
var aceHint$6 = "Time on the compute queues, read from amdgpu for any driver: MastaG's Mesa (async compute on by default) or the app's GFX1013 build. It only rises while a game really uses async compute.";
var aceInUse$6 = "Async compute (ACE) in use";
var aceMeasuring$6 = "Measuring…";
var advanced$6 = "Advanced";
var allSensors$6 = "All";
var apply$6 = "Apply";
var applyAutomatically$6 = "Apply when a game starts";
var applyChanges$6 = "Apply changes";
var assignProfile$6 = "Assign profile";
var automatic$6 = "Automatic";
var automaticApplyWarning$6 = "bc250-detect will test the CPU under load, derive the scale, and apply only the result it finds. Monitor temperatures and stability.";
var board$6 = "Board";
var boardSetup$6 = "Board setup";
var busyAction$6 = "Wait for the current operation to finish, refresh, and retry once.";
var busyCause$6 = "A previous press, Desktop workflow, or external toolkit still holds the hardware lock.";
var busyFailed$6 = "Another BC250 operation is still running.";
var cancel$6 = "Cancel";
var channel$6 = "PWM channel";
var close$6 = "Dismiss";
var compatApply$6 = "Apply compatibility";
var compatConfirm$6 = "Cyan restarts to apply this. If it was answering, your current frequency range is put back.";
var compatFixFrequency$6 = "Fix frequencies";
var compatFixMetrics$6 = "Fix metrics";
var compatHint$6 = "Only touch this if the readings above look wrong.";
var compatNeedsCyan$6 = "Install Cyan (or stop Oberon) from Desktop Mode to change this.";
var compatProcessWarning$6 = "The process reading goes through every open file of every program. With a game open, Cyan stops answering: the range, the +2000 MHz points and the voltage lab stop working until the game closes. busy-flag is the default.";
var compatSetMethod$6 = "Governor method";
var compatTitle$6 = "Compatibility";
var compatTemperature$6 = "Temperature reading";
var compatUsage$6 = "Usage reading";
var compute$6 = "COMPUTE UNITS";
var controller$6 = "Controller";
var cpuApplyAuto$6 = "Apply OC · automatic scale";
var cpuApplyManual$6 = "Apply OC · manual scale";
var cpuApplying$6 = "Applying CPU overclock";
var cpuCause$6 = "The detector, stress dependency, SMU helper, or selected profile did not complete safely.";
var cpuDetectHelp$6 = "Calibrates under load and applies the exact result";
var cpuDetected$6 = "Detected configuration";
var cpuFrequency$6 = "Target frequency";
var cpuGuidance$6 = "Review the validated profile in Desktop Mode.";
var cpuHelperUnavailable$6 = "The protected CPU helper is unavailable.";
var cpuLiveClock$6 = "Live frequency";
var cpuManual$6 = "Manual scale";
var cpuManualHelp$6 = "Requires automatic detection at this frequency";
var cpuNeedsDetection$6 = "Run temporary detection before applying or saving a profile.";
var cpuOperationFailed$6 = "The CPU operation failed.";
var cpuPleaseWait$6 = "Please wait · the test is running";
var cpuScale$6 = "SMU scale";
var cpuStatusUnavailable$6 = "The protected CPU state could not be read.";
var cpuTarget$6 = "Target";
var cpuTrial$6 = "SMU detector · thermal limit";
var cpuVerifyAction$6 = "Run automatic detection for this exact frequency in the current boot before saving it.";
var cpuVerifyCause$6 = "The same-boot detector evidence is missing or does not match the requested frequency and scale.";
var cpuVerifyFailed$6 = "The CPU result could not be verified.";
var cpuVidCeiling$6 = "1325 mV is the absolute ceiling, not a recommended target. Upstream recommends staying below 1300 mV.";
var cpuVoltage$6 = "Maximum VID";
var cuBackendAction$6 = "Prepare UMR in Desktop Mode, then sync the live CU map again.";
var cuBackendCause$6 = "UMR, its GPU database, or the live manager does not match the running stack.";
var cuBackendFailed$6 = "The Compute Units backend is not ready.";
var cuCause$6 = "The requested WGP map and the live AMDGPU topology did not agree.";
var cuGuidance$6 = "Refresh and review CU diagnostics if it repeats.";
var cuOperationFailed$6 = "The CU operation failed.";
var current$6 = "CURRENT";
var details$6 = "Technical details";
var detected$6 = "control ready";
var diagnosticCode$6 = "Diagnostic code";
var disableHighPoints$6 = "Disable >2000 MHz points";
var disableService$6 = "Disable service";
var disableServiceHint$6 = "Stops the {name} governor and removes it from boot. The GPU keeps the driver's own clocks until a governor runs again.";
var disabled$6 = "Disabled";
var editProfile$6 = "Edit profile";
var elapsed$6 = "Elapsed";
var enableHighPoints$6 = "Enable >2000 MHz points";
var enableService$6 = "Enable service";
var enableServiceHint$6 = "Starts the {name} governor now and at every boot. Only one GPU governor can run at a time.";
var enabled$6 = "Enabled";
var error$6 = "The change could not be verified";
var estimated$6 = "estimated";
var external$6 = "Topology changed outside Quick Access.";
var fan$6 = "FAN";
var fanBalanced$6 = "Balanced";
var fanBoost$6 = "Boost";
var fanCause$6 = "The NCT driver, hwmon route, PWM channel, or write read-back is unavailable.";
var fanGuidance$6 = "Return the channel to Automatic and retry.";
var fanOperationFailed$6 = "The fan operation failed.";
var fanPresets$6 = "Presets";
var fanPresetsHint$6 = "Each preset sets the active system fans together, never PWM2 or a header marked as a pump. Speeds start at 20 %.";
var fanQuiet$6 = "Quiet";
var fanRpmObserved$6 = "RPM observed";
var fanUnverified$6 = "wiring unverified";
var fanWiring$6 = "PWM 2 is the default channel; confirm pump/fan wiring before applying a manual speed.";
var fans$6 = "Fans";
var gameCpuNote$6 = "The CPU keeps its current tuning: its overclock is only trusted after a stress test, which cannot run every time a game starts.";
var gameNoProfile$6 = "No profile: it runs with your current settings";
var gameNotRunning$6 = "Start a game to give it its own GPU profile and fan preset.";
var gameProfileActive$6 = "ACTIVE";
var gameProfileApplied$6 = "Game profile applied";
var gameProfileNotApplied$6 = "Game profile not applied";
var gameProfileRestored$6 = "Your previous settings are back";
var gameProfileSave$6 = "Save for this game";
var gamesEmpty$6 = "No games saved yet.";
var gddr6Unavailable$6 = "Not detected · apply the SMU patch from Desktop Mode first.";
var governor$6 = "Governor";
var governorConflict$6 = "Cyan and Oberon are both active. Stop one in Desktop Mode.";
var governorMissing$6 = "Enable Cyan or Oberon in Desktop Mode.";
var governorService$6 = "Governor service";
var gpuAction$6 = "Refresh GPU status and verify the active governor in Desktop Mode.";
var gpuBusyCause$6 = "The GPU is not at the idle state required for this Oberon change.";
var gpuBusyGuidance$6 = "Wait for the GPU to return to 1000 MHz, then retry.";
var gpuCause$6 = "The active governor or live hardware state did not verify the requested change.";
var gpuDbusAction$6 = "In Desktop Mode, keep one governor active and wait for D-Bus to show Connected.";
var gpuDbusCause$6 = "Cyan is stopped, still starting, misconfigured, or conflicting with Oberon.";
var gpuDbusFailed$6 = "The GPU governor controls are not ready.";
var gpuLive$6 = "Live GPU";
var gpuOperationFailed$6 = "The GPU operation failed.";
var gpuRangeAction$6 = "Refresh and choose one of the GPU profiles or safe points currently displayed.";
var gpuRangeCause$6 = "The requested point is outside the safe table reported by the active governor.";
var gpuRangeFailed$6 = "The selected GPU range is not supported now.";
var gpuVoltage$6 = "Voltage";
var helperAction$6 = "Reinstall BC250 Control Center from Desktop Mode and repair Quick Access.";
var helperCause$6 = "The helper is absent, has incorrect root ownership, or can be modified by another user.";
var helperFailed$6 = "The protected BC250 helper is missing or unsafe.";
var hide$6 = "Hide details";
var highFrequencyCyanOnly$6 = "Available only while the Cyan governor is active.";
var highFrequencyPoints$6 = "TOML safe-points above 2000 MHz";
var highFrequencyPointsHint$6 = "Experimental. Not guaranteed stable and can crash the display or system. This only edits the TOML file; it does not change the live GPU range.";
var unlockFrequencies$6 = "Unlock frequencies";
var inputVoltage$6 = "Input";
var install$6 = "Install service";
var installExactProfile$6 = "Only the exact profile applied and verified during this boot will be installed.";
var keep$6 = "Keep target";
var layoutGrid$6 = "Grid";
var layoutList$6 = "List";
var likelyCause$6 = "Likely cause";
var liveRoutingUnchanged$6 = "Live routing will not change.";
var loadingCpu$6 = "Reading CPU helper and telemetry…";
var loadingGpu$6 = "Reading GPU status…";
var loadingTopology$6 = "Reading WGP topology…";
var manualApplyWarning$6 = "Stress-tested like on the desktop: 100 MHz steps up to the detected frequency with this scale held (about 1–2 min). If any step fails, the detected profile is restored. Watch temperature before installing the service.";
var memory$6 = "MEMORY";
var memoryAndVideo$6 = "Memory & video";
var mode$6 = "Mode";
var monitoring$6 = "Monitoring";
var more$6 = "More frequencies";
var next$6 = "Next step";
var no$6 = "No";
var oberonBusy$6 = "Wait for the GPU to return to 1000 MHz";
var oberonIdle$6 = "Idle changes only";
var oberonReady$6 = "Ready to change";
var operationInProgress$6 = "A hardware operation is running; GPU/CU status will resume once it finishes.";
var pending$6 = "pending";
var perGameProfiles$6 = "Per-game profiles";
var persistent$6 = "Persistent";
var personalization$6 = "Personalization";
var power$6 = "POWER";
var profileBalanced$6 = "Balanced";
var profileBenchmark$6 = "Benchmark";
var profileGaming$6 = "Gaming";
var profileRecovery$6 = "Recovery";
var protocolAction$6 = "Repair Quick Access in Desktop Mode, then restart Decky Loader.";
var protocolCause$6 = "Only part of BC250 Control Center was updated, or Decky kept an older plugin process running.";
var protocolFailed$6 = "Quick Access and its helper are different versions.";
var ramTotal$6 = "RAM total";
var ramUsed$6 = "RAM used";
var readOnly$6 = "read only";
var refreshInterval$6 = "Refresh interval";
var refreshIntervalHint$6 = "Controls how often the Monitor tab and GDDR6 sensors refresh. It does not slow down applying a change.";
var remove$6 = "Remove service";
var removeGame$6 = "Remove";
var restore$6 = "Restore live state";
var retryGuidance$6 = "Wait a few seconds and retry.";
var runAutomaticFirst$6 = "Run automatic scale first";
var safeCuMinimum$6 = "Quick Access keeps a safe 24 CU minimum.";
var safeRange$6 = "validated range";
var save$6 = "Save selection";
var savedGames$6 = "Saved games";
var sensorLayout$6 = "Sensor layout";
var serviceNotInstalled$6 = "No governor service is installed. Prepare one in Desktop Mode.";
var serviceRemovedBootProfile$6 = "The service is removed; the detected profile remains available during this boot.";
var serviceRunningBoot$6 = "Running · starts at boot";
var serviceRunningNoBoot$6 = "Running · not enabled at boot";
var serviceStopped$6 = "Stopped · off at boot";
var serviceStoppedBoot$6 = "Stopped · enabled at boot";
var settingsTab$6 = "Settings";
var snapshotWarning$6 = "The shared CU snapshot could not be updated. Refresh before making another CU change.";
var speed$6 = "PWM speed";
var stale$6 = "Data is stale";
var storage$6 = "STORAGE";
var storageTotal$6 = "Total";
var storageUsed$6 = "Used";
var stressMissing$6 = "The stress dependency required by bc250-detect is missing.";
var success$6 = "Change verified";
var swapTotal$6 = "Swap total";
var swapUsed$6 = "Swap used";
var target$6 = "CU target";
var timeoutAction$6 = "Check Desktop Mode for a running process or service error before retrying.";
var timeoutCause$6 = "A helper, service, hardware read-back, or external toolkit stopped responding.";
var timeoutFailed$6 = "The operation exceeded its safety time limit.";
var topologyUnavailable$6 = "WGP topology unavailable.";
var totalPower$6 = "Total power";
var ttmLimit$6 = "TTM limit";
var unavailable$6 = "unavailable";
var unchanged$6 = "No change";
var unknownCause$6 = "Quick Access received a failure that does not match a known component yet.";
var usage$6 = "Usage";
var voltageApplyPoints$6 = "Apply points";
var voltageConfirm$6 = "The Cyan governor restarts to read the new curve, then your current frequency range is restored. Test stability before relying on it.";
var voltageCustom$6 = "Custom";
var voltageDiscard$6 = "Discard";
var voltageGovernor$6 = "Governor";
var voltageHint$6 = "Adds voltage only to the points from 2000 MHz up. Below, adjust one point in 5 mV steps; the governor value is the floor.";
var voltageLab$6 = "Voltage laboratory";
var voltageNeedsCyan$6 = "Start the Cyan governor to change its voltage curve.";
var vramApply$6 = "Apply VRAM";
var vramApplyDescription$6 = "Writes the VRAM allocation directly to CMOS. Clock speed and memory timings are left untouched.";
var vramCurrentSize$6 = "Current size";
var vramPartition$6 = "VRAM PARTITION";
var vramPending$6 = "Change pending";
var vramRebootRequired$6 = "Takes effect after your next reboot.";
var vramUnavailable$6 = "VRAM partitioning is unavailable on this system.";
var vrmUnavailable$6 = "Not detected · check the power sensor guide.";
var yes$6 = "Yes";
var serviceStarting$6 = "Starting or failing to start · retrying";
var governorStopped$6 = "The governor service is not running. Use Enable service below.";
var governorUnresponsive$6 = "Cyan is not answering (the \"process\" usage reading blocks it while a game runs). Range controls will fail until it answers; switch Usage reading to busy-flag.";
var compatStaged$6 = "Cyan is not running: the change is saved and Cyan is restarted with it (if it is enabled) or uses it on its next start.";
var cpuPresetBoardAverage$6 = "Average board";
var cpuPresetMidPoint$6 = "Mid point";
var cpuPresetSafeMaximum$6 = "Safe maximum";
var cuKernelManaged$6 = "The BC-250 kernel manages the compute units (bc250_cc_write_mode=3) and unlocked all of them at boot. This tab is read-only; turn the kernel CU unlock off in Desktop Mode to change routing.";
var cpuMonitorApplying$6 = "Please wait: the CPU overclock at {target} MHz is being applied and stress-tested. Watch the temperatures while it runs.";
var cpuCoreLabel$6 = "Core";
var cpuCoreLocked$6 = "Locked";
var cpuCoresSummary$6 = "{active}/{total} cores · {threads} threads";
var cpuNow$6 = "Current clock";
var cpuTemperature$6 = "Temperature";
var cpuOcTitle$6 = "Overclock";
var cpuEstimatedVid$6 = "Estimated VID";
var cpuOnBoot$6 = "Applied at boot";
var cpuModeBoot$6 = "Boot service";
var cpuThermalLimit$6 = "Thermal limit";
var gpuDetails$6 = "Details";
var gpuActiveRange$6 = "Active range";
var gpuValidatedRange$6 = "Validated range";
var gpuMemoryClock$6 = "Memory clock";
var gpuSocClock$6 = "SoC clock";
var gpuFabricClock$6 = "Fabric clock";
var gddr6Monitoring$6 = "GDDR6 monitoring";
var gddr6MonitoringHint$6 = "Reads each memory chip's temperature through the SMU while it is on, for 10 minutes at most; then it turns itself off, as in the desktop app. The SMU is shared with the GPU governor and the CPU overclock.";
var gddr6Off$6 = "Monitoring is off";
var gddr6LiveButton$6 = "Monitor live";
var gddr6LiveLeft$6 = "Live · {minutes} min left";
var gddr6PatchButton$6 = "Apply the GDDR6 patch (this boot)";
var gddr6PatchTitle$6 = "Apply the GDDR6 temperature patch?";
var gddr6PatchConfirm$6 = "Writes the reviewed bc250-memory-temperature patch into the SMU so the memory temperatures can be read, until the next reboot. It is reverse-engineered and, by its own author, not fully verified: a wrong state could disturb GDDR6 traffic and cause instability or a crash. Only for P3.0 firmware; it waits if the GPU governor is starting.";
var gddr6PatchOk$6 = "Apply patch";
var gddr6PatchInactive$6 = "The GDDR6 patch is not applied this boot.";
var gddr6Patching$6 = "Applying the GDDR6 patch…";
var memoryMonitoring$6 = "Memory monitoring";
var ttmTitle$6 = "GPU MEMORY LIMIT";
var ttmHelp$6 = "How much system memory the GPU may use on top of its VRAM (GTT). Games that run out of VRAM spill into it.";
var ttmNow$6 = "GTT now";
var ttmNextBoot$6 = "Next boot";
var ttmKernelDefault$6 = "Kernel default";
var ttmSetElsewhereShort$6 = "set elsewhere";
var ttmSetElsewhere$6 = "This limit was set outside Control Center and is left as it is.";
var ttmReading$6 = "Reading the GPU memory limit…";
var ttmUnavailable$6 = "The GPU memory limit cannot be set on this system.";
var ttmApply$6 = "Apply limit";
var ttmApplyDescription$6 = "Saved as a kernel boot argument, the same one the desktop app uses. On Bazzite, rpm-ostree writes a new deployment, which can take a minute.";
var ttmGttOverride$6 = "amdgpu.gttsize={value} is set and overrides this limit; remove it first.";
var ttmLegacy$6 = "An older Control Center release re-applies a limit at every boot; apply or restore once to move it to the boot argument.";
var ttmVramPending$6 = "A new VRAM size is waiting: the next boot has {size} of system memory, so larger limits are not offered.";
var vramTtmConflict$6 = "The GPU memory limit set for the next boot ({limit}) is larger than the {size} of system memory this VRAM size leaves. Lower the limit afterwards.";
var ttmFailed$6 = "The GPU memory limit could not be changed.";
var ttmCause$6 = "This system cannot keep the boot argument, another tool already set the limit, or the boot loader or rpm-ostree refused the change.";
var ttmAction$6 = "Read the reason under GPU memory limit, then retry once the boot loader or rpm-ostree is idle.";
var gpuResets$6 = "GPU resets";
var gpuResetsNone$6 = "None this boot";
var gpuResetsHint$6 = "The kernel log shows the GPU hung since this boot started. The details are under GPU › Details.";
var privilegeFailed$6 = "Quick Access is not running with root rights.";
var privilegeAction$6 = "Restart Decky Loader; if it repeats, reinstall Quick Access from Desktop Mode.";
var contextFailed$6 = "This system cannot run Quick Access.";
var contextAction$6 = "Use BC250 Control Center in Desktop Mode on this system.";
var hardwareFailed$6 = "BC-250 hardware was not detected.";
var hardwareAction$6 = "Restart into the BC250 kernel and check that the GPU (1002:13fe) is listed.";
var requestFailed$6 = "The panel asked for a value that is not offered.";
var requestAction$6 = "Close and reopen Quick Access, then choose one of the values shown.";
var internalFailed$6 = "The helper stopped unexpectedly.";
var internalAction$6 = "Retry once; if it repeats, copy the details for support.";
var backendFailed$6 = "The plugin backend hit an unexpected error.";
var noResponseFailed$6 = "The plugin backend did not answer.";
var noResponseAction$6 = "Close and reopen Quick Access; if it repeats, restart Decky Loader.";
var gpuServiceFailed$6 = "The GPU governor service did not change.";
var gpuServiceAction$6 = "In Desktop Mode, keep only one governor enabled and check its service status.";
var gpuConflictFailed$6 = "Cyan and Oberon are both active.";
var gpuVerifyFailed$6 = "The GPU did not confirm the change.";
var gpuVoltageFailed$6 = "The GPU voltage curve was not changed.";
var gpuBusyFailed$6 = "The GPU is not idle.";
var cuKernelFailed$6 = "The kernel manages the Compute Units.";
var cuKernelAction$6 = "Turn the kernel CU unlock off in Desktop Mode to change routing here.";
var fanExternalFailed$6 = "The fan is handed to another program.";
var fanExternalAction$6 = "Take control back on the Desktop's Fans page first.";
var cpuServiceFailed$6 = "The CPU boot service did not change.";
var cpuServiceAction$6 = "Install it only after the exact profile passed its live test in this boot.";
var vramFailed$6 = "The VRAM size could not be changed.";
var vramAction$6 = "Choose one of the offered sizes; if it repeats, apply it from Desktop Mode.";
var gddr6Failed$6 = "The GDDR6 temperature patch was not applied.";
var gddr6Action$6 = "It needs P3.0 firmware and a GPU governor that has finished starting.";
var gameProfilesFailed$6 = "The per-game profile was not saved.";
var gameProfilesAction$6 = "Remove a game you no longer play, then save again.";
var desktopCode$6 = "Desktop code";
var exitStatus$6 = "Exit status";
var copyDetails$6 = "Copy details";
var copied$6 = "Details copied";
var copyFailed$6 = "Copying is not available here";
var pythonAction$6 = "The helper needs Python 3.11 or newer; update the system, then reinstall from Desktop Mode.";
var fanModeFirmware$6 = "BIOS";
var fanModeFixed$6 = "Fixed";
var fanModeCurve$6 = "Curve";
var fanModeMix$6 = "Mix";
var fanPump$6 = "Pump";
var fanStopped$6 = "Fan stopped";
var fanServiceDrives$6 = "The desktop's fan service drives this header. A speed set here pauses it until you resume it.";
var fanPumpFloor$6 = "This header drives a pump: it never runs below 30 %.";
var fanResume$6 = "Resume fan service";
var sleepTab$6 = "Sleep";
var sleepTitle$6 = "NATIVE SLEEP";
var sleepStatus$6 = "BOOT READINESS";
var sleepMode$6 = "SLEEP BUTTON MODE";
var sleepPowerOff$6 = "POWER OFF BEHAVIOR";
var sleepHibernateDisk$6 = "S4 HIBERNATION SHUTDOWN";
var sleepActions$6 = "QUICK ACTIONS";
var sleepNotInstalled$6 = "bc250-native-sleep is not installed";
var sleepInstallHint$6 = "Install it from BC250 Control Center → Additional Settings → Compatibility → System.";
var sleepLoading$6 = "Checking bc250-native-sleep…";
var sleepModeS3$6 = "S3";
var sleepModeS4$6 = "S4";
var sleepModePause$6 = "Pause";
var sleepDescS3$6 = "ACPI S3 (~10 W): <1 s down, ~6–15 s wake. Keeps your game & session alive.";
var sleepDescS4$6 = "Hibernation S4 (~5.5 W): saves RAM to disk and powers off. Preserves all unlocked cores.";
var sleepDescPause$6 = "Quick Pause: freezes game (SIGSTOP), mutes audio, sleeps TV & quiets fans (65°C guard). Instant wake, keeps all cores.";
var sleepUnlockedWarn$6 = "8-core unlock: S3 wakes with 6 cores until reboot. Use S4 or Quick Pause to keep all 8.";
var sleepShutdownDefault$6 = "Normal";
var sleepShutdownWake$6 = "USB Wake";
var sleepShutdownDefaultDesc$6 = "Standard S5 power off with GPE wake disabled (prevents spontaneous wakeups).";
var sleepShutdownWakeDesc$6 = "Uses S4-zram path (~5 W) so a wired or 2.4 GHz gamepad in a blue USB 3.0 port powers the board on.";
var sleepDiskPlatform$6 = "Platform";
var sleepDiskShutdown$6 = "Shutdown";
var sleepDiskDesc$6 = "Switch to Shutdown if ACPI Platform leaves fans or LEDs on after hibernating.";
var sleepNow$6 = "Sleep Now";
var sleepHibernateNow$6 = "Hibernate (S4)";
var sleepPauseNow$6 = "Quick Pause";
var sleepResumeNow$6 = "Resume Pause";
var sleepReady$6 = "Ready";
var sleepOff$6 = "Off";
var sleepThreads$6 = "CPU threads";
var sleepModule$6 = "bc250_pm module";
var en = {
	sleepDiskStorage: sleepDiskStorage$6,
	sleepEightCores: sleepEightCores$6,
	sleepInstant: sleepInstant$6,
	sleepHibernateStatus: sleepHibernateStatus$6,
	waitingForSample: waitingForSample$6,
	accentBlue: accentBlue$6,
	accentColor: accentColor$6,
	accentCyan: accentCyan$6,
	accentGreen: accentGreen$6,
	accentOrange: accentOrange$6,
	accentPurple: accentPurple$6,
	accentWhite: accentWhite$6,
	aceHint: aceHint$6,
	aceInUse: aceInUse$6,
	aceMeasuring: aceMeasuring$6,
	advanced: advanced$6,
	allSensors: allSensors$6,
	apply: apply$6,
	applyAutomatically: applyAutomatically$6,
	applyChanges: applyChanges$6,
	assignProfile: assignProfile$6,
	automatic: automatic$6,
	automaticApplyWarning: automaticApplyWarning$6,
	board: board$6,
	boardSetup: boardSetup$6,
	busyAction: busyAction$6,
	busyCause: busyCause$6,
	busyFailed: busyFailed$6,
	cancel: cancel$6,
	channel: channel$6,
	close: close$6,
	compatApply: compatApply$6,
	compatConfirm: compatConfirm$6,
	compatFixFrequency: compatFixFrequency$6,
	compatFixMetrics: compatFixMetrics$6,
	compatHint: compatHint$6,
	compatNeedsCyan: compatNeedsCyan$6,
	compatProcessWarning: compatProcessWarning$6,
	compatSetMethod: compatSetMethod$6,
	compatTitle: compatTitle$6,
	compatTemperature: compatTemperature$6,
	compatUsage: compatUsage$6,
	compute: compute$6,
	controller: controller$6,
	cpuApplyAuto: cpuApplyAuto$6,
	cpuApplyManual: cpuApplyManual$6,
	cpuApplying: cpuApplying$6,
	cpuCause: cpuCause$6,
	cpuDetectHelp: cpuDetectHelp$6,
	cpuDetected: cpuDetected$6,
	cpuFrequency: cpuFrequency$6,
	cpuGuidance: cpuGuidance$6,
	cpuHelperUnavailable: cpuHelperUnavailable$6,
	cpuLiveClock: cpuLiveClock$6,
	cpuManual: cpuManual$6,
	cpuManualHelp: cpuManualHelp$6,
	cpuNeedsDetection: cpuNeedsDetection$6,
	cpuOperationFailed: cpuOperationFailed$6,
	cpuPleaseWait: cpuPleaseWait$6,
	cpuScale: cpuScale$6,
	cpuStatusUnavailable: cpuStatusUnavailable$6,
	cpuTarget: cpuTarget$6,
	cpuTrial: cpuTrial$6,
	cpuVerifyAction: cpuVerifyAction$6,
	cpuVerifyCause: cpuVerifyCause$6,
	cpuVerifyFailed: cpuVerifyFailed$6,
	cpuVidCeiling: cpuVidCeiling$6,
	cpuVoltage: cpuVoltage$6,
	cuBackendAction: cuBackendAction$6,
	cuBackendCause: cuBackendCause$6,
	cuBackendFailed: cuBackendFailed$6,
	cuCause: cuCause$6,
	cuGuidance: cuGuidance$6,
	cuOperationFailed: cuOperationFailed$6,
	current: current$6,
	details: details$6,
	detected: detected$6,
	diagnosticCode: diagnosticCode$6,
	disableHighPoints: disableHighPoints$6,
	disableService: disableService$6,
	disableServiceHint: disableServiceHint$6,
	disabled: disabled$6,
	editProfile: editProfile$6,
	elapsed: elapsed$6,
	enableHighPoints: enableHighPoints$6,
	enableService: enableService$6,
	enableServiceHint: enableServiceHint$6,
	enabled: enabled$6,
	error: error$6,
	estimated: estimated$6,
	external: external$6,
	fan: fan$6,
	fanBalanced: fanBalanced$6,
	fanBoost: fanBoost$6,
	fanCause: fanCause$6,
	fanGuidance: fanGuidance$6,
	fanOperationFailed: fanOperationFailed$6,
	fanPresets: fanPresets$6,
	fanPresetsHint: fanPresetsHint$6,
	fanQuiet: fanQuiet$6,
	fanRpmObserved: fanRpmObserved$6,
	fanUnverified: fanUnverified$6,
	fanWiring: fanWiring$6,
	fans: fans$6,
	gameCpuNote: gameCpuNote$6,
	gameNoProfile: gameNoProfile$6,
	gameNotRunning: gameNotRunning$6,
	gameProfileActive: gameProfileActive$6,
	gameProfileApplied: gameProfileApplied$6,
	gameProfileNotApplied: gameProfileNotApplied$6,
	gameProfileRestored: gameProfileRestored$6,
	gameProfileSave: gameProfileSave$6,
	gamesEmpty: gamesEmpty$6,
	gddr6Unavailable: gddr6Unavailable$6,
	governor: governor$6,
	governorConflict: governorConflict$6,
	governorMissing: governorMissing$6,
	governorService: governorService$6,
	gpuAction: gpuAction$6,
	gpuBusyCause: gpuBusyCause$6,
	gpuBusyGuidance: gpuBusyGuidance$6,
	gpuCause: gpuCause$6,
	gpuDbusAction: gpuDbusAction$6,
	gpuDbusCause: gpuDbusCause$6,
	gpuDbusFailed: gpuDbusFailed$6,
	gpuLive: gpuLive$6,
	gpuOperationFailed: gpuOperationFailed$6,
	gpuRangeAction: gpuRangeAction$6,
	gpuRangeCause: gpuRangeCause$6,
	gpuRangeFailed: gpuRangeFailed$6,
	gpuVoltage: gpuVoltage$6,
	helperAction: helperAction$6,
	helperCause: helperCause$6,
	helperFailed: helperFailed$6,
	hide: hide$6,
	highFrequencyCyanOnly: highFrequencyCyanOnly$6,
	highFrequencyPoints: highFrequencyPoints$6,
	highFrequencyPointsHint: highFrequencyPointsHint$6,
	unlockFrequencies: unlockFrequencies$6,
	inputVoltage: inputVoltage$6,
	install: install$6,
	installExactProfile: installExactProfile$6,
	keep: keep$6,
	layoutGrid: layoutGrid$6,
	layoutList: layoutList$6,
	likelyCause: likelyCause$6,
	liveRoutingUnchanged: liveRoutingUnchanged$6,
	loadingCpu: loadingCpu$6,
	loadingGpu: loadingGpu$6,
	loadingTopology: loadingTopology$6,
	manualApplyWarning: manualApplyWarning$6,
	memory: memory$6,
	memoryAndVideo: memoryAndVideo$6,
	mode: mode$6,
	monitoring: monitoring$6,
	more: more$6,
	next: next$6,
	no: no$6,
	oberonBusy: oberonBusy$6,
	oberonIdle: oberonIdle$6,
	oberonReady: oberonReady$6,
	operationInProgress: operationInProgress$6,
	pending: pending$6,
	perGameProfiles: perGameProfiles$6,
	persistent: persistent$6,
	personalization: personalization$6,
	power: power$6,
	profileBalanced: profileBalanced$6,
	profileBenchmark: profileBenchmark$6,
	profileGaming: profileGaming$6,
	profileRecovery: profileRecovery$6,
	protocolAction: protocolAction$6,
	protocolCause: protocolCause$6,
	protocolFailed: protocolFailed$6,
	ramTotal: ramTotal$6,
	ramUsed: ramUsed$6,
	readOnly: readOnly$6,
	refreshInterval: refreshInterval$6,
	refreshIntervalHint: refreshIntervalHint$6,
	remove: remove$6,
	removeGame: removeGame$6,
	restore: restore$6,
	retryGuidance: retryGuidance$6,
	runAutomaticFirst: runAutomaticFirst$6,
	safeCuMinimum: safeCuMinimum$6,
	safeRange: safeRange$6,
	save: save$6,
	savedGames: savedGames$6,
	sensorLayout: sensorLayout$6,
	serviceNotInstalled: serviceNotInstalled$6,
	serviceRemovedBootProfile: serviceRemovedBootProfile$6,
	serviceRunningBoot: serviceRunningBoot$6,
	serviceRunningNoBoot: serviceRunningNoBoot$6,
	serviceStopped: serviceStopped$6,
	serviceStoppedBoot: serviceStoppedBoot$6,
	settingsTab: settingsTab$6,
	snapshotWarning: snapshotWarning$6,
	speed: speed$6,
	stale: stale$6,
	storage: storage$6,
	storageTotal: storageTotal$6,
	storageUsed: storageUsed$6,
	stressMissing: stressMissing$6,
	success: success$6,
	swapTotal: swapTotal$6,
	swapUsed: swapUsed$6,
	target: target$6,
	timeoutAction: timeoutAction$6,
	timeoutCause: timeoutCause$6,
	timeoutFailed: timeoutFailed$6,
	topologyUnavailable: topologyUnavailable$6,
	totalPower: totalPower$6,
	ttmLimit: ttmLimit$6,
	unavailable: unavailable$6,
	unchanged: unchanged$6,
	unknownCause: unknownCause$6,
	usage: usage$6,
	voltageApplyPoints: voltageApplyPoints$6,
	voltageConfirm: voltageConfirm$6,
	voltageCustom: voltageCustom$6,
	voltageDiscard: voltageDiscard$6,
	voltageGovernor: voltageGovernor$6,
	voltageHint: voltageHint$6,
	voltageLab: voltageLab$6,
	voltageNeedsCyan: voltageNeedsCyan$6,
	vramApply: vramApply$6,
	vramApplyDescription: vramApplyDescription$6,
	vramCurrentSize: vramCurrentSize$6,
	vramPartition: vramPartition$6,
	vramPending: vramPending$6,
	vramRebootRequired: vramRebootRequired$6,
	vramUnavailable: vramUnavailable$6,
	vrmUnavailable: vrmUnavailable$6,
	yes: yes$6,
	serviceStarting: serviceStarting$6,
	governorStopped: governorStopped$6,
	governorUnresponsive: governorUnresponsive$6,
	compatStaged: compatStaged$6,
	cpuPresetBoardAverage: cpuPresetBoardAverage$6,
	cpuPresetMidPoint: cpuPresetMidPoint$6,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$6,
	cuKernelManaged: cuKernelManaged$6,
	cpuMonitorApplying: cpuMonitorApplying$6,
	cpuCoreLabel: cpuCoreLabel$6,
	cpuCoreLocked: cpuCoreLocked$6,
	cpuCoresSummary: cpuCoresSummary$6,
	cpuNow: cpuNow$6,
	cpuTemperature: cpuTemperature$6,
	cpuOcTitle: cpuOcTitle$6,
	cpuEstimatedVid: cpuEstimatedVid$6,
	cpuOnBoot: cpuOnBoot$6,
	cpuModeBoot: cpuModeBoot$6,
	cpuThermalLimit: cpuThermalLimit$6,
	gpuDetails: gpuDetails$6,
	gpuActiveRange: gpuActiveRange$6,
	gpuValidatedRange: gpuValidatedRange$6,
	gpuMemoryClock: gpuMemoryClock$6,
	gpuSocClock: gpuSocClock$6,
	gpuFabricClock: gpuFabricClock$6,
	gddr6Monitoring: gddr6Monitoring$6,
	gddr6MonitoringHint: gddr6MonitoringHint$6,
	gddr6Off: gddr6Off$6,
	gddr6LiveButton: gddr6LiveButton$6,
	gddr6LiveLeft: gddr6LiveLeft$6,
	gddr6PatchButton: gddr6PatchButton$6,
	gddr6PatchTitle: gddr6PatchTitle$6,
	gddr6PatchConfirm: gddr6PatchConfirm$6,
	gddr6PatchOk: gddr6PatchOk$6,
	gddr6PatchInactive: gddr6PatchInactive$6,
	gddr6Patching: gddr6Patching$6,
	memoryMonitoring: memoryMonitoring$6,
	ttmTitle: ttmTitle$6,
	ttmHelp: ttmHelp$6,
	ttmNow: ttmNow$6,
	ttmNextBoot: ttmNextBoot$6,
	ttmKernelDefault: ttmKernelDefault$6,
	ttmSetElsewhereShort: ttmSetElsewhereShort$6,
	ttmSetElsewhere: ttmSetElsewhere$6,
	ttmReading: ttmReading$6,
	ttmUnavailable: ttmUnavailable$6,
	ttmApply: ttmApply$6,
	ttmApplyDescription: ttmApplyDescription$6,
	ttmGttOverride: ttmGttOverride$6,
	ttmLegacy: ttmLegacy$6,
	ttmVramPending: ttmVramPending$6,
	vramTtmConflict: vramTtmConflict$6,
	ttmFailed: ttmFailed$6,
	ttmCause: ttmCause$6,
	ttmAction: ttmAction$6,
	gpuResets: gpuResets$6,
	gpuResetsNone: gpuResetsNone$6,
	gpuResetsHint: gpuResetsHint$6,
	privilegeFailed: privilegeFailed$6,
	privilegeAction: privilegeAction$6,
	contextFailed: contextFailed$6,
	contextAction: contextAction$6,
	hardwareFailed: hardwareFailed$6,
	hardwareAction: hardwareAction$6,
	requestFailed: requestFailed$6,
	requestAction: requestAction$6,
	internalFailed: internalFailed$6,
	internalAction: internalAction$6,
	backendFailed: backendFailed$6,
	noResponseFailed: noResponseFailed$6,
	noResponseAction: noResponseAction$6,
	gpuServiceFailed: gpuServiceFailed$6,
	gpuServiceAction: gpuServiceAction$6,
	gpuConflictFailed: gpuConflictFailed$6,
	gpuVerifyFailed: gpuVerifyFailed$6,
	gpuVoltageFailed: gpuVoltageFailed$6,
	gpuBusyFailed: gpuBusyFailed$6,
	cuKernelFailed: cuKernelFailed$6,
	cuKernelAction: cuKernelAction$6,
	fanExternalFailed: fanExternalFailed$6,
	fanExternalAction: fanExternalAction$6,
	cpuServiceFailed: cpuServiceFailed$6,
	cpuServiceAction: cpuServiceAction$6,
	vramFailed: vramFailed$6,
	vramAction: vramAction$6,
	gddr6Failed: gddr6Failed$6,
	gddr6Action: gddr6Action$6,
	gameProfilesFailed: gameProfilesFailed$6,
	gameProfilesAction: gameProfilesAction$6,
	desktopCode: desktopCode$6,
	exitStatus: exitStatus$6,
	copyDetails: copyDetails$6,
	copied: copied$6,
	copyFailed: copyFailed$6,
	pythonAction: pythonAction$6,
	fanModeFirmware: fanModeFirmware$6,
	fanModeFixed: fanModeFixed$6,
	fanModeCurve: fanModeCurve$6,
	fanModeMix: fanModeMix$6,
	fanPump: fanPump$6,
	fanStopped: fanStopped$6,
	fanServiceDrives: fanServiceDrives$6,
	fanPumpFloor: fanPumpFloor$6,
	fanResume: fanResume$6,
	sleepTab: sleepTab$6,
	sleepTitle: sleepTitle$6,
	sleepStatus: sleepStatus$6,
	sleepMode: sleepMode$6,
	sleepPowerOff: sleepPowerOff$6,
	sleepHibernateDisk: sleepHibernateDisk$6,
	sleepActions: sleepActions$6,
	sleepNotInstalled: sleepNotInstalled$6,
	sleepInstallHint: sleepInstallHint$6,
	sleepLoading: sleepLoading$6,
	sleepModeS3: sleepModeS3$6,
	sleepModeS4: sleepModeS4$6,
	sleepModePause: sleepModePause$6,
	sleepDescS3: sleepDescS3$6,
	sleepDescS4: sleepDescS4$6,
	sleepDescPause: sleepDescPause$6,
	sleepUnlockedWarn: sleepUnlockedWarn$6,
	sleepShutdownDefault: sleepShutdownDefault$6,
	sleepShutdownWake: sleepShutdownWake$6,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$6,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$6,
	sleepDiskPlatform: sleepDiskPlatform$6,
	sleepDiskShutdown: sleepDiskShutdown$6,
	sleepDiskDesc: sleepDiskDesc$6,
	sleepNow: sleepNow$6,
	sleepHibernateNow: sleepHibernateNow$6,
	sleepPauseNow: sleepPauseNow$6,
	sleepResumeNow: sleepResumeNow$6,
	sleepReady: sleepReady$6,
	sleepOff: sleepOff$6,
	sleepThreads: sleepThreads$6,
	sleepModule: sleepModule$6
};

var sleepDiskStorage$5 = "En disco";
var sleepEightCores$5 = "8 núcleos";
var sleepInstant$5 = "Instantánea";
var sleepHibernateStatus$5 = "Hibernación S4";
var waitingForSample$5 = "Esperando una lectura";
var accentBlue$5 = "Azul";
var accentColor$5 = "Color de acento";
var accentCyan$5 = "Cian";
var accentGreen$5 = "Verde";
var accentOrange$5 = "Naranja";
var accentPurple$5 = "Morado";
var accentWhite$5 = "Blanco";
var aceHint$5 = "Tiempo en las colas de cómputo, leído de amdgpu con cualquier driver: el Mesa de MastaG (async compute activo por defecto) o el GFX1013 de la app. Solo sube cuando un juego usa de verdad el async compute.";
var aceInUse$5 = "Async compute (ACE) en uso";
var aceMeasuring$5 = "Midiendo…";
var advanced$5 = "Avanzado";
var allSensors$5 = "Todos";
var apply$5 = "Aplicar";
var applyAutomatically$5 = "Aplicar al abrir un juego";
var applyChanges$5 = "Aplicar cambios";
var assignProfile$5 = "Asignar perfil";
var automatic$5 = "Automático";
var automaticApplyWarning$5 = "bc250-detect probará la CPU bajo carga, derivará la escala y aplicará únicamente el resultado encontrado. Supervisa temperaturas y estabilidad.";
var board$5 = "Placa";
var boardSetup$5 = "Configuración de placa";
var busyAction$5 = "Espera a que termine la operación, actualiza y vuelve a intentarlo una vez.";
var busyCause$5 = "Una acción anterior, un flujo de Escritorio o un toolkit externo mantiene ocupado el hardware.";
var busyFailed$5 = "Todavía hay otra operación de BC250 en ejecución.";
var cancel$5 = "Cancelar";
var channel$5 = "Canal PWM";
var close$5 = "Cerrar";
var compatApply$5 = "Aplicar compatibilidad";
var compatConfirm$5 = "Cyan se reinicia para aplicarlo. Si respondía, se restaura tu rango de frecuencia actual.";
var compatFixFrequency$5 = "Corregir frecuencias";
var compatFixMetrics$5 = "Corregir métricas";
var compatHint$5 = "Tocalo sólo si las lecturas de arriba se ven mal.";
var compatNeedsCyan$5 = "Instala Cyan (o detén Oberon) desde Modo Escritorio para cambiar esto.";
var compatProcessWarning$5 = "La lectura process recorre cada archivo abierto de cada programa. Con un juego abierto, Cyan deja de responder: el rango, los puntos +2000 MHz y el laboratorio de voltaje no funcionan hasta que el juego se cierra. busy-flag es la opción predeterminada.";
var compatSetMethod$5 = "Método del governor";
var compatTitle$5 = "Compatibilidad";
var compatTemperature$5 = "LECTURA DE TEMPERATURA";
var compatUsage$5 = "Lectura de uso";
var compute$5 = "COMPUTE UNITS";
var controller$5 = "Controlador";
var cpuApplyAuto$5 = "Aplicar OC · escala automática";
var cpuApplyManual$5 = "Aplicar OC · escala manual";
var cpuApplying$5 = "Aplicando overclock de CPU";
var cpuCause$5 = "El detector, la dependencia stress, el helper SMU o el perfil elegido no terminaron de forma segura.";
var cpuDetectHelp$5 = "Calibra bajo carga y aplica el resultado exacto";
var cpuDetected$5 = "Configuración detectada";
var cpuFrequency$5 = "Frecuencia objetivo";
var cpuGuidance$5 = "Revisa el perfil validado en Modo Escritorio.";
var cpuHelperUnavailable$5 = "El helper CPU protegido no está disponible.";
var cpuLiveClock$5 = "Frecuencia en vivo";
var cpuManual$5 = "Escala manual";
var cpuManualHelp$5 = "Requiere una detección automática de esta frecuencia";
var cpuNeedsDetection$5 = "Ejecuta la detección temporal antes de aplicar o guardar un perfil.";
var cpuOperationFailed$5 = "Falló la operación de CPU.";
var cpuPleaseWait$5 = "Espera un momento · la prueba está ejecutándose";
var cpuScale$5 = "Escala SMU";
var cpuStatusUnavailable$5 = "No se pudo leer el estado protegido de CPU.";
var cpuTarget$5 = "Objetivo";
var cpuTrial$5 = "Detector SMU · límite térmico";
var cpuVerifyAction$5 = "Ejecuta la detección automática para esta frecuencia exacta durante el arranque actual antes de guardarla.";
var cpuVerifyCause$5 = "Falta la evidencia del detector de este arranque o no coincide con la frecuencia y escala solicitadas.";
var cpuVerifyFailed$5 = "No se pudo verificar el resultado de CPU.";
var cpuVidCeiling$5 = "1325 mV es el límite absoluto, no un objetivo recomendado. Upstream recomienda mantenerse por debajo de 1300 mV.";
var cpuVoltage$5 = "VID máximo";
var cuBackendAction$5 = "Prepara UMR en Modo Escritorio y vuelve a sincronizar el mapa CU vivo.";
var cuBackendCause$5 = "UMR, su base de datos GPU o el live manager no coinciden con el stack en ejecución.";
var cuBackendFailed$5 = "El backend de Unidades de Cómputo no está listo.";
var cuCause$5 = "El mapa WGP solicitado y la topología AMDGPU en vivo no coincidieron.";
var cuGuidance$5 = "Actualiza el estado y revisa Diagnóstico CU si se repite.";
var cuOperationFailed$5 = "Falló la operación de CU.";
var current$5 = "ACTUAL";
var details$5 = "Detalles técnicos";
var detected$5 = "control listo";
var diagnosticCode$5 = "Código de diagnóstico";
var disableHighPoints$5 = "Desactivar puntos >2000 MHz";
var disableService$5 = "Desactivar servicio";
var disableServiceHint$5 = "Detiene el gobernador {name} y lo quita del arranque. La GPU queda con las frecuencias del controlador hasta que vuelva a ejecutarse un gobernador.";
var disabled$5 = "Inactivo";
var editProfile$5 = "Editar perfil";
var elapsed$5 = "Tiempo";
var enableHighPoints$5 = "Activar puntos >2000 MHz";
var enableService$5 = "Activar servicio";
var enableServiceHint$5 = "Inicia el gobernador {name} ahora y en cada arranque. Solo puede ejecutarse un gobernador de GPU a la vez.";
var enabled$5 = "Activo";
var error$5 = "No se pudo verificar el cambio";
var estimated$5 = "estimados";
var external$5 = "La topología cambió fuera de Quick Access.";
var fan$5 = "VENTILADOR";
var fanBalanced$5 = "Equilibrado";
var fanBoost$5 = "Intenso";
var fanCause$5 = "El driver NCT, la ruta hwmon, el canal PWM o la verificación de escritura no están disponibles.";
var fanGuidance$5 = "Devuelve el canal a Automático y vuelve a intentarlo.";
var fanOperationFailed$5 = "Falló la operación del ventilador.";
var fanPresets$5 = "Preajustes";
var fanPresetsHint$5 = "Cada preajuste ajusta a la vez los ventiladores del sistema activos, nunca PWM2 ni un conector marcado como bomba. Las velocidades empiezan en 20 %.";
var fanQuiet$5 = "Silencio";
var fanRpmObserved$5 = "RPM observadas";
var fanUnverified$5 = "cableado sin verificar";
var fanWiring$5 = "PWM 2 es el canal predeterminado; confirma el cableado de bomba/ventilador antes de aplicar una velocidad manual.";
var fans$5 = "Ventiladores";
var gameCpuNote$5 = "La CPU mantiene su ajuste actual: su overclock solo es fiable tras una prueba de estrés, que no puede ejecutarse cada vez que abres un juego.";
var gameNoProfile$5 = "Sin perfil: usa tu configuración actual";
var gameNotRunning$5 = "Abre un juego para asignarle su propio perfil de GPU y ventiladores.";
var gameProfileActive$5 = "ACTIVO";
var gameProfileApplied$5 = "Perfil del juego aplicado";
var gameProfileNotApplied$5 = "No se aplicó el perfil del juego";
var gameProfileRestored$5 = "Se restauró tu configuración anterior";
var gameProfileSave$5 = "Guardar para este juego";
var gamesEmpty$5 = "Aún no hay juegos guardados.";
var gddr6Unavailable$5 = "No detectado · aplica primero el parche SMU desde el modo Escritorio.";
var governor$5 = "Gobernador";
var governorConflict$5 = "Cyan y Oberon están activos. Detén uno desde Modo Escritorio.";
var governorMissing$5 = "Activa Cyan u Oberon desde Modo Escritorio.";
var governorService$5 = "Servicio del gobernador";
var gpuAction$5 = "Actualiza el estado de GPU y verifica el governor activo en Modo Escritorio.";
var gpuBusyCause$5 = "La GPU no está en el estado de reposo requerido para este cambio de Oberon.";
var gpuBusyGuidance$5 = "Espera a que la GPU vuelva a 1000 MHz y reintenta.";
var gpuCause$5 = "El governor activo o el estado vivo del hardware no verificó el cambio solicitado.";
var gpuDbusAction$5 = "En Modo Escritorio deja un solo governor activo y espera a que D-Bus indique Conectado.";
var gpuDbusCause$5 = "Cyan está detenido, iniciando, mal configurado o en conflicto con Oberon.";
var gpuDbusFailed$5 = "Los controles del governor de GPU todavía no están listos.";
var gpuLive$5 = "GPU en vivo";
var gpuOperationFailed$5 = "Falló la operación de GPU.";
var gpuRangeAction$5 = "Actualiza y elige uno de los perfiles o puntos seguros de GPU mostrados.";
var gpuRangeCause$5 = "El punto solicitado queda fuera de la tabla segura informada por el governor activo.";
var gpuRangeFailed$5 = "El rango de GPU seleccionado no es compatible ahora.";
var gpuVoltage$5 = "Voltaje";
var helperAction$5 = "Reinstala BC250 Control Center desde Modo Escritorio y repara Quick Access.";
var helperCause$5 = "El helper no existe, no pertenece a root o puede ser modificado por otro usuario.";
var helperFailed$5 = "El helper protegido de BC250 falta o no es seguro.";
var hide$5 = "Ocultar detalles";
var highFrequencyCyanOnly$5 = "Disponible solo con el gobernador Cyan activo.";
var highFrequencyPoints$5 = "Puntos TOML por encima de 2000 MHz";
var highFrequencyPointsHint$5 = "Experimental. No garantiza estabilidad y puede colgar la pantalla o el sistema. Esto solo edita el archivo TOML; no cambia el rango de GPU en vivo.";
var unlockFrequencies$5 = "Desbloquear frecuencias";
var inputVoltage$5 = "Entrada";
var install$5 = "Instalar servicio";
var installExactProfile$5 = "Se instalará exactamente el perfil aplicado y verificado en este arranque.";
var keep$5 = "Conservar objetivo";
var layoutGrid$5 = "Cuadrícula";
var layoutList$5 = "Lista";
var likelyCause$5 = "Causa probable";
var liveRoutingUnchanged$5 = "El ruteo vivo no cambiará.";
var loadingCpu$5 = "Leyendo helper y telemetría de CPU…";
var loadingGpu$5 = "Leyendo estado de la GPU…";
var loadingTopology$5 = "Leyendo topología WGP…";
var manualApplyWarning$5 = "Se prueba con estrés como en escritorio: pasos de 100 MHz hasta la frecuencia detectada con esta escala fija (1–2 min aprox.). Si un paso falla, se restaura el perfil detectado. Vigila la temperatura antes de instalar el servicio.";
var memory$5 = "MEMORIA";
var memoryAndVideo$5 = "Memoria y video";
var mode$5 = "Modo";
var monitoring$5 = "Monitorización";
var more$5 = "Más frecuencias";
var next$5 = "Siguiente paso";
var no$5 = "No";
var oberonBusy$5 = "Espera a que la GPU vuelva a 1000 MHz";
var oberonIdle$5 = "Cambios solo en reposo";
var oberonReady$5 = "Listo para cambiar";
var operationInProgress$5 = "Hay una operación en curso; el estado de GPU/CU se retoma cuando termine.";
var pending$5 = "pendiente";
var perGameProfiles$5 = "Perfiles por juego";
var persistent$5 = "Persistente";
var personalization$5 = "Personalización";
var power$5 = "ENERGÍA";
var profileBalanced$5 = "Equilibrado";
var profileBenchmark$5 = "Benchmark";
var profileGaming$5 = "Juegos";
var profileRecovery$5 = "Recuperación";
var protocolAction$5 = "Repara Quick Access en Modo Escritorio y reinicia Decky Loader.";
var protocolCause$5 = "Solo se actualizó una parte de BC250 Control Center o Decky mantuvo un proceso antiguo del plugin.";
var protocolFailed$5 = "Quick Access y su helper tienen versiones diferentes.";
var ramTotal$5 = "RAM total";
var ramUsed$5 = "RAM usada";
var readOnly$5 = "solo lectura";
var refreshInterval$5 = "Intervalo de actualización";
var refreshIntervalHint$5 = "Controla cada cuánto se actualizan la pestaña Monitorización y los sensores GDDR6. No afecta la velocidad al aplicar un cambio.";
var remove$5 = "Eliminar servicio";
var removeGame$5 = "Quitar";
var restore$5 = "Restaurar estado vivo";
var retryGuidance$5 = "Espera unos segundos y vuelve a intentarlo.";
var runAutomaticFirst$5 = "Ejecuta primero la escala automática";
var safeCuMinimum$5 = "Quick Access mantiene un mínimo seguro de 24 CU.";
var safeRange$5 = "rango validado";
var save$5 = "Guardar selección";
var savedGames$5 = "Juegos guardados";
var sensorLayout$5 = "Diseño de sensores";
var serviceNotInstalled$5 = "No hay ningún servicio de gobernador instalado. Prepara uno desde Modo Escritorio.";
var serviceRemovedBootProfile$5 = "Se elimina el servicio; el perfil detectado se conserva durante este arranque.";
var serviceRunningBoot$5 = "En ejecución · inicia con el sistema";
var serviceRunningNoBoot$5 = "En ejecución · no inicia con el sistema";
var serviceStopped$5 = "Detenido · desactivado al iniciar";
var serviceStoppedBoot$5 = "Detenido · activo al iniciar";
var settingsTab$5 = "Configuración";
var snapshotWarning$5 = "No se pudo actualizar la instantánea CU compartida. Actualiza antes de realizar otro cambio CU.";
var speed$5 = "Velocidad PWM";
var stale$5 = "Datos desactualizados";
var storage$5 = "ALMACENAMIENTO";
var storageTotal$5 = "Total";
var storageUsed$5 = "Usado";
var stressMissing$5 = "Falta la dependencia stress para ejecutar bc250-detect.";
var success$5 = "Cambio verificado";
var swapTotal$5 = "Swap total";
var swapUsed$5 = "Swap usado";
var target$5 = "CU objetivo";
var timeoutAction$5 = "Revisa en Modo Escritorio si sigue un proceso activo o existe un error de servicio.";
var timeoutCause$5 = "Un helper, servicio, lectura del hardware o toolkit externo dejó de responder.";
var timeoutFailed$5 = "La operación superó su límite de tiempo seguro.";
var topologyUnavailable$5 = "Topología WGP no disponible.";
var totalPower$5 = "Potencia total";
var ttmLimit$5 = "Límite TTM";
var unavailable$5 = "no disponible";
var unchanged$5 = "Sin cambios";
var unknownCause$5 = "Quick Access recibió un fallo que todavía no coincide con un componente conocido.";
var usage$5 = "Uso";
var voltageApplyPoints$5 = "Aplicar puntos";
var voltageConfirm$5 = "El gobernador Cyan se reinicia para leer la nueva curva y luego se restaura tu rango de frecuencia actual. Prueba la estabilidad antes de confiar en ella.";
var voltageCustom$5 = "Personalizado";
var voltageDiscard$5 = "Descartar";
var voltageGovernor$5 = "Gobernador";
var voltageHint$5 = "Solo suma voltaje a los puntos desde 2000 MHz. Abajo puedes ajustar un punto en pasos de 5 mV; el valor del gobernador es el mínimo.";
var voltageLab$5 = "Laboratorio de voltaje";
var voltageNeedsCyan$5 = "Inicia el gobernador Cyan para cambiar su curva de voltaje.";
var vramApply$5 = "Aplicar VRAM";
var vramApplyDescription$5 = "Escribe la asignación de VRAM directamente en la CMOS. La velocidad de reloj y los tiempos de memoria no se modifican.";
var vramCurrentSize$5 = "Tamaño actual";
var vramPartition$5 = "PARTICIÓN DE VRAM";
var vramPending$5 = "Cambio pendiente";
var vramRebootRequired$5 = "Se aplica tras el próximo reinicio.";
var vramUnavailable$5 = "La partición de VRAM no está disponible en este sistema.";
var vrmUnavailable$5 = "No detectado · revisa la guía del sensor de alimentación.";
var yes$5 = "Sí";
var serviceStarting$5 = "Arrancando o fallando al arrancar · reintentando";
var governorStopped$5 = "El servicio del governor no está en ejecución. Usa Activar servicio abajo.";
var governorUnresponsive$5 = "Cyan no responde (la lectura de uso \"process\" lo bloquea con un juego abierto). Los controles de rango fallarán hasta que responda; cambia Lectura de uso a busy-flag.";
var compatStaged$5 = "Cyan no está en ejecución: el cambio se guarda y Cyan se reinicia con él (si está habilitado) o lo usará en su próximo arranque.";
var cpuPresetBoardAverage$5 = "Placa promedio";
var cpuPresetMidPoint$5 = "Punto medio";
var cpuPresetSafeMaximum$5 = "Máximo seguro";
var cuKernelManaged$5 = "El kernel BC-250 gestiona las Compute Units (bc250_cc_write_mode=3) y las desbloqueó todas al arrancar. Esta pestaña es de solo lectura; desactiva el desbloqueo por kernel en Modo Escritorio para cambiar el enrutado.";
var cpuMonitorApplying$5 = "Espera un momento: se está aplicando y probando el OC de CPU a {target} MHz. Vigila las temperaturas mientras dura.";
var cpuCoreLabel$5 = "Núcleo";
var cpuCoreLocked$5 = "Bloqueado";
var cpuCoresSummary$5 = "{active}/{total} núcleos · {threads} hilos";
var cpuNow$5 = "Frecuencia actual";
var cpuTemperature$5 = "Temperatura";
var cpuOcTitle$5 = "Overclock";
var cpuEstimatedVid$5 = "VID estimado";
var cpuOnBoot$5 = "Aplicado al arrancar";
var cpuModeBoot$5 = "Servicio de arranque";
var cpuThermalLimit$5 = "Límite térmico";
var gpuDetails$5 = "Detalles";
var gpuActiveRange$5 = "Rango activo";
var gpuValidatedRange$5 = "Rango validado";
var gpuMemoryClock$5 = "Reloj de memoria";
var gpuSocClock$5 = "Reloj del SoC";
var gpuFabricClock$5 = "Reloj de fabric";
var gddr6Monitoring$5 = "Monitoreo de GDDR6";
var gddr6MonitoringHint$5 = "Lee la temperatura de cada chip de memoria a través de la SMU mientras esté encendido, 10 minutos como máximo; luego se apaga solo, como en la app de escritorio. La SMU la comparten el governor de GPU y el OC de CPU.";
var gddr6Off$5 = "Monitoreo apagado";
var gddr6LiveButton$5 = "Monitorizar en vivo";
var gddr6LiveLeft$5 = "En vivo · quedan {minutes} min";
var gddr6PatchButton$5 = "Aplicar parche GDDR6 (este arranque)";
var gddr6PatchTitle$5 = "¿Aplicar el parche de temperatura GDDR6?";
var gddr6PatchConfirm$5 = "Escribe en la SMU el parche revisado de bc250-memory-temperature para poder leer las temperaturas de la memoria, hasta el próximo reinicio. Es ingeniería inversa y, según su propio autor, no está totalmente verificado: un estado incorrecto podría alterar el tráfico de la GDDR6 y causar inestabilidad o un cuelgue. Solo para firmware P3.0; espera si el governor de GPU está arrancando.";
var gddr6PatchOk$5 = "Aplicar parche";
var gddr6PatchInactive$5 = "El parche GDDR6 no está aplicado en este arranque.";
var gddr6Patching$5 = "Aplicando el parche GDDR6…";
var memoryMonitoring$5 = "Monitoreo de memoria";
var ttmTitle$5 = "LÍMITE DE MEMORIA GPU";
var ttmHelp$5 = "Cuánta memoria del sistema puede usar la GPU además de su VRAM (GTT). Los juegos que se quedan sin VRAM la usan.";
var ttmNow$5 = "GTT ahora";
var ttmNextBoot$5 = "Próximo arranque";
var ttmKernelDefault$5 = "Valor del kernel";
var ttmSetElsewhereShort$5 = "fijado por otro";
var ttmSetElsewhere$5 = "Este límite se fijó fuera de Control Center y se deja como está.";
var ttmReading$5 = "Leyendo el límite de memoria GPU…";
var ttmUnavailable$5 = "En este sistema no se puede fijar el límite de memoria GPU.";
var ttmApply$5 = "Aplicar límite";
var ttmApplyDescription$5 = "Se guarda como argumento de arranque del kernel, el mismo que usa la aplicación de escritorio. En Bazzite, rpm-ostree crea un nuevo despliegue y puede tardar un minuto.";
var ttmGttOverride$5 = "amdgpu.gttsize={value} está fijado y anula este límite; quítalo primero.";
var ttmLegacy$5 = "Una versión anterior de Control Center vuelve a aplicar un límite en cada arranque; aplica o restaura una vez para pasarlo al argumento de arranque.";
var ttmVramPending$5 = "Hay un nuevo tamaño de VRAM pendiente: el próximo arranque tendrá {size} de memoria del sistema, así que no se ofrecen límites mayores.";
var vramTtmConflict$5 = "El límite de memoria GPU fijado para el próximo arranque ({limit}) es mayor que los {size} de memoria del sistema que deja este tamaño de VRAM. Bájalo después.";
var ttmFailed$5 = "No se pudo cambiar el límite de memoria GPU.";
var ttmCause$5 = "Este sistema no puede conservar el argumento de arranque, otra herramienta ya fijó el límite, o el gestor de arranque o rpm-ostree rechazó el cambio.";
var ttmAction$5 = "Lee el motivo bajo Límite de memoria GPU y reintenta cuando el gestor de arranque o rpm-ostree esté libre.";
var gpuResets$5 = "Reinicios de GPU";
var gpuResetsNone$5 = "Ninguno desde el arranque";
var gpuResetsHint$5 = "El registro del kernel muestra que la GPU se colgó desde que arrancó el equipo. Los detalles están en GPU › Detalles.";
var privilegeFailed$5 = "Quick Access no se está ejecutando con permisos de root.";
var privilegeAction$5 = "Reinicia Decky Loader; si se repite, reinstala Quick Access desde Modo Escritorio.";
var contextFailed$5 = "Este sistema no puede ejecutar Quick Access.";
var contextAction$5 = "Usa BC250 Control Center en Modo Escritorio en este sistema.";
var hardwareFailed$5 = "No se detectó el hardware BC-250.";
var hardwareAction$5 = "Reinicia con el kernel BC250 y comprueba que la GPU (1002:13fe) aparece.";
var requestFailed$5 = "El panel pidió un valor que no se ofrece.";
var requestAction$5 = "Cierra y vuelve a abrir Quick Access, y elige uno de los valores mostrados.";
var internalFailed$5 = "El helper se detuvo de forma inesperada.";
var internalAction$5 = "Inténtalo una vez más; si se repite, copia los detalles para soporte.";
var backendFailed$5 = "El backend del plugin tuvo un error inesperado.";
var noResponseFailed$5 = "El backend del plugin no respondió.";
var noResponseAction$5 = "Cierra y vuelve a abrir Quick Access; si se repite, reinicia Decky Loader.";
var gpuServiceFailed$5 = "El servicio del gobernador de GPU no cambió.";
var gpuServiceAction$5 = "En Modo Escritorio, deja un solo gobernador activado y revisa el estado de su servicio.";
var gpuConflictFailed$5 = "Cyan y Oberon están activos a la vez.";
var gpuVerifyFailed$5 = "La GPU no confirmó el cambio.";
var gpuVoltageFailed$5 = "La curva de voltaje de la GPU no se cambió.";
var gpuBusyFailed$5 = "La GPU no está en reposo.";
var cuKernelFailed$5 = "El kernel gestiona las Compute Units.";
var cuKernelAction$5 = "Desactiva el desbloqueo de CU del kernel en Modo Escritorio para cambiar el enrutado aquí.";
var fanExternalFailed$5 = "El ventilador está cedido a otro programa.";
var fanExternalAction$5 = "Primero recupera el control en la página Ventiladores del escritorio.";
var cpuServiceFailed$5 = "El servicio de arranque de la CPU no cambió.";
var cpuServiceAction$5 = "Instálalo solo después de que el perfil exacto pase su prueba en vivo en este arranque.";
var vramFailed$5 = "No se pudo cambiar el tamaño de VRAM.";
var vramAction$5 = "Elige uno de los tamaños ofrecidos; si se repite, aplícalo desde Modo Escritorio.";
var gddr6Failed$5 = "No se aplicó el parche de temperatura GDDR6.";
var gddr6Action$5 = "Necesita firmware P3.0 y un gobernador de GPU que ya haya terminado de arrancar.";
var gameProfilesFailed$5 = "No se guardó el perfil por juego.";
var gameProfilesAction$5 = "Quita un juego que ya no uses y vuelve a guardar.";
var desktopCode$5 = "Código de escritorio";
var exitStatus$5 = "Estado de salida";
var copyDetails$5 = "Copiar detalles";
var copied$5 = "Detalles copiados";
var copyFailed$5 = "Copiar no está disponible aquí";
var pythonAction$5 = "El helper necesita Python 3.11 o posterior; actualiza el sistema y reinstala desde Modo Escritorio.";
var fanModeFirmware$5 = "BIOS";
var fanModeFixed$5 = "Fija";
var fanModeCurve$5 = "Curva";
var fanModeMix$5 = "Mezcla";
var fanPump$5 = "Bomba";
var fanStopped$5 = "Ventilador detenido";
var fanServiceDrives$5 = "El servicio de ventiladores del escritorio controla este conector. Una velocidad puesta aquí lo pausa hasta que lo reanudes.";
var fanPumpFloor$5 = "Este conector mueve una bomba: nunca baja del 30 %.";
var fanResume$5 = "Reanudar servicio de ventiladores";
var sleepTab$5 = "Suspensión";
var sleepTitle$5 = "SUSPENSIÓN NATIVA";
var sleepStatus$5 = "ESTADO DEL ARRANQUE";
var sleepMode$5 = "MODO DEL BOTÓN SUSPENDER";
var sleepPowerOff$5 = "COMPORTAMIENTO AL APAGAR";
var sleepHibernateDisk$5 = "APAGADO DE HIBERNACIÓN S4";
var sleepActions$5 = "ACCIONES RÁPIDAS";
var sleepNotInstalled$5 = "bc250-native-sleep no está instalado";
var sleepInstallHint$5 = "Instálalo desde BC250 Control Center → Ajustes adicionales → Compatibilidad → Sistema.";
var sleepLoading$5 = "Comprobando bc250-native-sleep…";
var sleepModeS3$5 = "S3";
var sleepModeS4$5 = "S4";
var sleepModePause$5 = "Pausa";
var sleepDescS3$5 = "ACPI S3 (~10 W): se suspende en menos de 1 s y se reanuda en unos 6–15 s. Conserva el juego y la sesión.";
var sleepDescS4$5 = "Hibernación S4 (~5,5 W): guarda la RAM en disco y apaga el equipo. Conserva todos los núcleos desbloqueados.";
var sleepDescPause$5 = "Pausa rápida: congela el juego (SIGSTOP), silencia el audio, pone el televisor en espera y reduce la velocidad de los ventiladores (protección a 65 °C). Reanudación instantánea con todos los núcleos.";
var sleepUnlockedWarn$5 = "Con 8 núcleos desbloqueados, S3 vuelve con 6 hasta el próximo reinicio. Usa S4 o Pausa rápida para mantener los 8.";
var sleepShutdownDefault$5 = "Normal";
var sleepShutdownWake$5 = "Activación por USB";
var sleepShutdownDefaultDesc$5 = "Apagado S5 normal con GPE desactivado (evita encendidos espontáneos).";
var sleepShutdownWakeDesc$5 = "Usa S4 con zram (~5 W). Puedes encender la placa con un mando con cable o un receptor de 2,4 GHz en un puerto azul USB 3.0.";
var sleepDiskPlatform$5 = "Plataforma";
var sleepDiskShutdown$5 = "Apagado";
var sleepDiskDesc$5 = "Elige «Apagado» si el modo «Plataforma» de ACPI deja encendidos los ventiladores o los LED tras hibernar.";
var sleepNow$5 = "Suspender";
var sleepHibernateNow$5 = "Hibernar (S4)";
var sleepPauseNow$5 = "Pausa rápida";
var sleepResumeNow$5 = "Reanudar pausa";
var sleepReady$5 = "Listo";
var sleepOff$5 = "Inactivo";
var sleepThreads$5 = "Hilos de CPU";
var sleepModule$5 = "Módulo bc250_pm";
var es = {
	sleepDiskStorage: sleepDiskStorage$5,
	sleepEightCores: sleepEightCores$5,
	sleepInstant: sleepInstant$5,
	sleepHibernateStatus: sleepHibernateStatus$5,
	waitingForSample: waitingForSample$5,
	accentBlue: accentBlue$5,
	accentColor: accentColor$5,
	accentCyan: accentCyan$5,
	accentGreen: accentGreen$5,
	accentOrange: accentOrange$5,
	accentPurple: accentPurple$5,
	accentWhite: accentWhite$5,
	aceHint: aceHint$5,
	aceInUse: aceInUse$5,
	aceMeasuring: aceMeasuring$5,
	advanced: advanced$5,
	allSensors: allSensors$5,
	apply: apply$5,
	applyAutomatically: applyAutomatically$5,
	applyChanges: applyChanges$5,
	assignProfile: assignProfile$5,
	automatic: automatic$5,
	automaticApplyWarning: automaticApplyWarning$5,
	board: board$5,
	boardSetup: boardSetup$5,
	busyAction: busyAction$5,
	busyCause: busyCause$5,
	busyFailed: busyFailed$5,
	cancel: cancel$5,
	channel: channel$5,
	close: close$5,
	compatApply: compatApply$5,
	compatConfirm: compatConfirm$5,
	compatFixFrequency: compatFixFrequency$5,
	compatFixMetrics: compatFixMetrics$5,
	compatHint: compatHint$5,
	compatNeedsCyan: compatNeedsCyan$5,
	compatProcessWarning: compatProcessWarning$5,
	compatSetMethod: compatSetMethod$5,
	compatTitle: compatTitle$5,
	compatTemperature: compatTemperature$5,
	compatUsage: compatUsage$5,
	compute: compute$5,
	controller: controller$5,
	cpuApplyAuto: cpuApplyAuto$5,
	cpuApplyManual: cpuApplyManual$5,
	cpuApplying: cpuApplying$5,
	cpuCause: cpuCause$5,
	cpuDetectHelp: cpuDetectHelp$5,
	cpuDetected: cpuDetected$5,
	cpuFrequency: cpuFrequency$5,
	cpuGuidance: cpuGuidance$5,
	cpuHelperUnavailable: cpuHelperUnavailable$5,
	cpuLiveClock: cpuLiveClock$5,
	cpuManual: cpuManual$5,
	cpuManualHelp: cpuManualHelp$5,
	cpuNeedsDetection: cpuNeedsDetection$5,
	cpuOperationFailed: cpuOperationFailed$5,
	cpuPleaseWait: cpuPleaseWait$5,
	cpuScale: cpuScale$5,
	cpuStatusUnavailable: cpuStatusUnavailable$5,
	cpuTarget: cpuTarget$5,
	cpuTrial: cpuTrial$5,
	cpuVerifyAction: cpuVerifyAction$5,
	cpuVerifyCause: cpuVerifyCause$5,
	cpuVerifyFailed: cpuVerifyFailed$5,
	cpuVidCeiling: cpuVidCeiling$5,
	cpuVoltage: cpuVoltage$5,
	cuBackendAction: cuBackendAction$5,
	cuBackendCause: cuBackendCause$5,
	cuBackendFailed: cuBackendFailed$5,
	cuCause: cuCause$5,
	cuGuidance: cuGuidance$5,
	cuOperationFailed: cuOperationFailed$5,
	current: current$5,
	details: details$5,
	detected: detected$5,
	diagnosticCode: diagnosticCode$5,
	disableHighPoints: disableHighPoints$5,
	disableService: disableService$5,
	disableServiceHint: disableServiceHint$5,
	disabled: disabled$5,
	editProfile: editProfile$5,
	elapsed: elapsed$5,
	enableHighPoints: enableHighPoints$5,
	enableService: enableService$5,
	enableServiceHint: enableServiceHint$5,
	enabled: enabled$5,
	error: error$5,
	estimated: estimated$5,
	external: external$5,
	fan: fan$5,
	fanBalanced: fanBalanced$5,
	fanBoost: fanBoost$5,
	fanCause: fanCause$5,
	fanGuidance: fanGuidance$5,
	fanOperationFailed: fanOperationFailed$5,
	fanPresets: fanPresets$5,
	fanPresetsHint: fanPresetsHint$5,
	fanQuiet: fanQuiet$5,
	fanRpmObserved: fanRpmObserved$5,
	fanUnverified: fanUnverified$5,
	fanWiring: fanWiring$5,
	fans: fans$5,
	gameCpuNote: gameCpuNote$5,
	gameNoProfile: gameNoProfile$5,
	gameNotRunning: gameNotRunning$5,
	gameProfileActive: gameProfileActive$5,
	gameProfileApplied: gameProfileApplied$5,
	gameProfileNotApplied: gameProfileNotApplied$5,
	gameProfileRestored: gameProfileRestored$5,
	gameProfileSave: gameProfileSave$5,
	gamesEmpty: gamesEmpty$5,
	gddr6Unavailable: gddr6Unavailable$5,
	governor: governor$5,
	governorConflict: governorConflict$5,
	governorMissing: governorMissing$5,
	governorService: governorService$5,
	gpuAction: gpuAction$5,
	gpuBusyCause: gpuBusyCause$5,
	gpuBusyGuidance: gpuBusyGuidance$5,
	gpuCause: gpuCause$5,
	gpuDbusAction: gpuDbusAction$5,
	gpuDbusCause: gpuDbusCause$5,
	gpuDbusFailed: gpuDbusFailed$5,
	gpuLive: gpuLive$5,
	gpuOperationFailed: gpuOperationFailed$5,
	gpuRangeAction: gpuRangeAction$5,
	gpuRangeCause: gpuRangeCause$5,
	gpuRangeFailed: gpuRangeFailed$5,
	gpuVoltage: gpuVoltage$5,
	helperAction: helperAction$5,
	helperCause: helperCause$5,
	helperFailed: helperFailed$5,
	hide: hide$5,
	highFrequencyCyanOnly: highFrequencyCyanOnly$5,
	highFrequencyPoints: highFrequencyPoints$5,
	highFrequencyPointsHint: highFrequencyPointsHint$5,
	unlockFrequencies: unlockFrequencies$5,
	inputVoltage: inputVoltage$5,
	install: install$5,
	installExactProfile: installExactProfile$5,
	keep: keep$5,
	layoutGrid: layoutGrid$5,
	layoutList: layoutList$5,
	likelyCause: likelyCause$5,
	liveRoutingUnchanged: liveRoutingUnchanged$5,
	loadingCpu: loadingCpu$5,
	loadingGpu: loadingGpu$5,
	loadingTopology: loadingTopology$5,
	manualApplyWarning: manualApplyWarning$5,
	memory: memory$5,
	memoryAndVideo: memoryAndVideo$5,
	mode: mode$5,
	monitoring: monitoring$5,
	more: more$5,
	next: next$5,
	no: no$5,
	oberonBusy: oberonBusy$5,
	oberonIdle: oberonIdle$5,
	oberonReady: oberonReady$5,
	operationInProgress: operationInProgress$5,
	pending: pending$5,
	perGameProfiles: perGameProfiles$5,
	persistent: persistent$5,
	personalization: personalization$5,
	power: power$5,
	profileBalanced: profileBalanced$5,
	profileBenchmark: profileBenchmark$5,
	profileGaming: profileGaming$5,
	profileRecovery: profileRecovery$5,
	protocolAction: protocolAction$5,
	protocolCause: protocolCause$5,
	protocolFailed: protocolFailed$5,
	ramTotal: ramTotal$5,
	ramUsed: ramUsed$5,
	readOnly: readOnly$5,
	refreshInterval: refreshInterval$5,
	refreshIntervalHint: refreshIntervalHint$5,
	remove: remove$5,
	removeGame: removeGame$5,
	restore: restore$5,
	retryGuidance: retryGuidance$5,
	runAutomaticFirst: runAutomaticFirst$5,
	safeCuMinimum: safeCuMinimum$5,
	safeRange: safeRange$5,
	save: save$5,
	savedGames: savedGames$5,
	sensorLayout: sensorLayout$5,
	serviceNotInstalled: serviceNotInstalled$5,
	serviceRemovedBootProfile: serviceRemovedBootProfile$5,
	serviceRunningBoot: serviceRunningBoot$5,
	serviceRunningNoBoot: serviceRunningNoBoot$5,
	serviceStopped: serviceStopped$5,
	serviceStoppedBoot: serviceStoppedBoot$5,
	settingsTab: settingsTab$5,
	snapshotWarning: snapshotWarning$5,
	speed: speed$5,
	stale: stale$5,
	storage: storage$5,
	storageTotal: storageTotal$5,
	storageUsed: storageUsed$5,
	stressMissing: stressMissing$5,
	success: success$5,
	swapTotal: swapTotal$5,
	swapUsed: swapUsed$5,
	target: target$5,
	timeoutAction: timeoutAction$5,
	timeoutCause: timeoutCause$5,
	timeoutFailed: timeoutFailed$5,
	topologyUnavailable: topologyUnavailable$5,
	totalPower: totalPower$5,
	ttmLimit: ttmLimit$5,
	unavailable: unavailable$5,
	unchanged: unchanged$5,
	unknownCause: unknownCause$5,
	usage: usage$5,
	voltageApplyPoints: voltageApplyPoints$5,
	voltageConfirm: voltageConfirm$5,
	voltageCustom: voltageCustom$5,
	voltageDiscard: voltageDiscard$5,
	voltageGovernor: voltageGovernor$5,
	voltageHint: voltageHint$5,
	voltageLab: voltageLab$5,
	voltageNeedsCyan: voltageNeedsCyan$5,
	vramApply: vramApply$5,
	vramApplyDescription: vramApplyDescription$5,
	vramCurrentSize: vramCurrentSize$5,
	vramPartition: vramPartition$5,
	vramPending: vramPending$5,
	vramRebootRequired: vramRebootRequired$5,
	vramUnavailable: vramUnavailable$5,
	vrmUnavailable: vrmUnavailable$5,
	yes: yes$5,
	serviceStarting: serviceStarting$5,
	governorStopped: governorStopped$5,
	governorUnresponsive: governorUnresponsive$5,
	compatStaged: compatStaged$5,
	cpuPresetBoardAverage: cpuPresetBoardAverage$5,
	cpuPresetMidPoint: cpuPresetMidPoint$5,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$5,
	cuKernelManaged: cuKernelManaged$5,
	cpuMonitorApplying: cpuMonitorApplying$5,
	cpuCoreLabel: cpuCoreLabel$5,
	cpuCoreLocked: cpuCoreLocked$5,
	cpuCoresSummary: cpuCoresSummary$5,
	cpuNow: cpuNow$5,
	cpuTemperature: cpuTemperature$5,
	cpuOcTitle: cpuOcTitle$5,
	cpuEstimatedVid: cpuEstimatedVid$5,
	cpuOnBoot: cpuOnBoot$5,
	cpuModeBoot: cpuModeBoot$5,
	cpuThermalLimit: cpuThermalLimit$5,
	gpuDetails: gpuDetails$5,
	gpuActiveRange: gpuActiveRange$5,
	gpuValidatedRange: gpuValidatedRange$5,
	gpuMemoryClock: gpuMemoryClock$5,
	gpuSocClock: gpuSocClock$5,
	gpuFabricClock: gpuFabricClock$5,
	gddr6Monitoring: gddr6Monitoring$5,
	gddr6MonitoringHint: gddr6MonitoringHint$5,
	gddr6Off: gddr6Off$5,
	gddr6LiveButton: gddr6LiveButton$5,
	gddr6LiveLeft: gddr6LiveLeft$5,
	gddr6PatchButton: gddr6PatchButton$5,
	gddr6PatchTitle: gddr6PatchTitle$5,
	gddr6PatchConfirm: gddr6PatchConfirm$5,
	gddr6PatchOk: gddr6PatchOk$5,
	gddr6PatchInactive: gddr6PatchInactive$5,
	gddr6Patching: gddr6Patching$5,
	memoryMonitoring: memoryMonitoring$5,
	ttmTitle: ttmTitle$5,
	ttmHelp: ttmHelp$5,
	ttmNow: ttmNow$5,
	ttmNextBoot: ttmNextBoot$5,
	ttmKernelDefault: ttmKernelDefault$5,
	ttmSetElsewhereShort: ttmSetElsewhereShort$5,
	ttmSetElsewhere: ttmSetElsewhere$5,
	ttmReading: ttmReading$5,
	ttmUnavailable: ttmUnavailable$5,
	ttmApply: ttmApply$5,
	ttmApplyDescription: ttmApplyDescription$5,
	ttmGttOverride: ttmGttOverride$5,
	ttmLegacy: ttmLegacy$5,
	ttmVramPending: ttmVramPending$5,
	vramTtmConflict: vramTtmConflict$5,
	ttmFailed: ttmFailed$5,
	ttmCause: ttmCause$5,
	ttmAction: ttmAction$5,
	gpuResets: gpuResets$5,
	gpuResetsNone: gpuResetsNone$5,
	gpuResetsHint: gpuResetsHint$5,
	privilegeFailed: privilegeFailed$5,
	privilegeAction: privilegeAction$5,
	contextFailed: contextFailed$5,
	contextAction: contextAction$5,
	hardwareFailed: hardwareFailed$5,
	hardwareAction: hardwareAction$5,
	requestFailed: requestFailed$5,
	requestAction: requestAction$5,
	internalFailed: internalFailed$5,
	internalAction: internalAction$5,
	backendFailed: backendFailed$5,
	noResponseFailed: noResponseFailed$5,
	noResponseAction: noResponseAction$5,
	gpuServiceFailed: gpuServiceFailed$5,
	gpuServiceAction: gpuServiceAction$5,
	gpuConflictFailed: gpuConflictFailed$5,
	gpuVerifyFailed: gpuVerifyFailed$5,
	gpuVoltageFailed: gpuVoltageFailed$5,
	gpuBusyFailed: gpuBusyFailed$5,
	cuKernelFailed: cuKernelFailed$5,
	cuKernelAction: cuKernelAction$5,
	fanExternalFailed: fanExternalFailed$5,
	fanExternalAction: fanExternalAction$5,
	cpuServiceFailed: cpuServiceFailed$5,
	cpuServiceAction: cpuServiceAction$5,
	vramFailed: vramFailed$5,
	vramAction: vramAction$5,
	gddr6Failed: gddr6Failed$5,
	gddr6Action: gddr6Action$5,
	gameProfilesFailed: gameProfilesFailed$5,
	gameProfilesAction: gameProfilesAction$5,
	desktopCode: desktopCode$5,
	exitStatus: exitStatus$5,
	copyDetails: copyDetails$5,
	copied: copied$5,
	copyFailed: copyFailed$5,
	pythonAction: pythonAction$5,
	fanModeFirmware: fanModeFirmware$5,
	fanModeFixed: fanModeFixed$5,
	fanModeCurve: fanModeCurve$5,
	fanModeMix: fanModeMix$5,
	fanPump: fanPump$5,
	fanStopped: fanStopped$5,
	fanServiceDrives: fanServiceDrives$5,
	fanPumpFloor: fanPumpFloor$5,
	fanResume: fanResume$5,
	sleepTab: sleepTab$5,
	sleepTitle: sleepTitle$5,
	sleepStatus: sleepStatus$5,
	sleepMode: sleepMode$5,
	sleepPowerOff: sleepPowerOff$5,
	sleepHibernateDisk: sleepHibernateDisk$5,
	sleepActions: sleepActions$5,
	sleepNotInstalled: sleepNotInstalled$5,
	sleepInstallHint: sleepInstallHint$5,
	sleepLoading: sleepLoading$5,
	sleepModeS3: sleepModeS3$5,
	sleepModeS4: sleepModeS4$5,
	sleepModePause: sleepModePause$5,
	sleepDescS3: sleepDescS3$5,
	sleepDescS4: sleepDescS4$5,
	sleepDescPause: sleepDescPause$5,
	sleepUnlockedWarn: sleepUnlockedWarn$5,
	sleepShutdownDefault: sleepShutdownDefault$5,
	sleepShutdownWake: sleepShutdownWake$5,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$5,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$5,
	sleepDiskPlatform: sleepDiskPlatform$5,
	sleepDiskShutdown: sleepDiskShutdown$5,
	sleepDiskDesc: sleepDiskDesc$5,
	sleepNow: sleepNow$5,
	sleepHibernateNow: sleepHibernateNow$5,
	sleepPauseNow: sleepPauseNow$5,
	sleepResumeNow: sleepResumeNow$5,
	sleepReady: sleepReady$5,
	sleepOff: sleepOff$5,
	sleepThreads: sleepThreads$5,
	sleepModule: sleepModule$5
};

var sleepDiskStorage$4 = "En disco";
var sleepEightCores$4 = "8 núcleos";
var sleepInstant$4 = "Instantánea";
var sleepHibernateStatus$4 = "Hibernación S4";
var waitingForSample$4 = "Esperando una lectura";
var accentBlue$4 = "Azul";
var accentColor$4 = "Color de acento";
var accentCyan$4 = "Cian";
var accentGreen$4 = "Verde";
var accentOrange$4 = "Naranja";
var accentPurple$4 = "Morado";
var accentWhite$4 = "Blanco";
var aceHint$4 = "Tiempo en las colas de cómputo, leído de amdgpu con cualquier driver: el Mesa de MastaG (async compute activo por defecto) o el GFX1013 de la app. Solo sube cuando un juego usa de verdad el async compute.";
var aceInUse$4 = "Async compute (ACE) en uso";
var aceMeasuring$4 = "Midiendo…";
var advanced$4 = "Avanzado";
var allSensors$4 = "Todos";
var apply$4 = "Aplicar";
var applyAutomatically$4 = "Aplicar al abrir un juego";
var applyChanges$4 = "Aplicar cambios";
var assignProfile$4 = "Asignar perfil";
var automatic$4 = "Automático";
var automaticApplyWarning$4 = "bc250-detect probará la CPU bajo carga, derivará la escala y aplicará únicamente el resultado encontrado. Supervisa temperaturas y estabilidad.";
var board$4 = "Placa";
var boardSetup$4 = "Configuración de placa";
var busyAction$4 = "Espera a que termine la operación, actualiza y vuelve a intentarlo una vez.";
var busyCause$4 = "Una acción anterior, un flujo de Escritorio o un toolkit externo mantiene ocupado el hardware.";
var busyFailed$4 = "Todavía hay otra operación de BC250 en ejecución.";
var cancel$4 = "Cancelar";
var channel$4 = "Canal PWM";
var close$4 = "Cerrar";
var compatApply$4 = "Aplicar compatibilidad";
var compatConfirm$4 = "Cyan se reinicia para aplicarlo. Si respondía, se restaura tu rango de frecuencia actual.";
var compatFixFrequency$4 = "Corregir frecuencias";
var compatFixMetrics$4 = "Corregir métricas";
var compatHint$4 = "Tocalo sólo si las lecturas de arriba se ven mal.";
var compatNeedsCyan$4 = "Instala Cyan (o detén Oberon) desde Modo Escritorio para cambiar esto.";
var compatProcessWarning$4 = "La lectura process recorre cada archivo abierto de cada programa. Con un juego abierto, Cyan deja de responder: el rango, los puntos +2000 MHz y el laboratorio de voltaje no funcionan hasta que el juego se cierra. busy-flag es la opción predeterminada.";
var compatSetMethod$4 = "Método del governor";
var compatTitle$4 = "Compatibilidad";
var compatTemperature$4 = "LECTURA DE TEMPERATURA";
var compatUsage$4 = "Lectura de uso";
var compute$4 = "COMPUTE UNITS";
var controller$4 = "Controlador";
var cpuApplyAuto$4 = "Aplicar OC · escala automática";
var cpuApplyManual$4 = "Aplicar OC · escala manual";
var cpuApplying$4 = "Aplicando overclock de CPU";
var cpuCause$4 = "El detector, la dependencia stress, el helper SMU o el perfil elegido no terminaron de forma segura.";
var cpuDetectHelp$4 = "Calibra bajo carga y aplica el resultado exacto";
var cpuDetected$4 = "Configuración detectada";
var cpuFrequency$4 = "Frecuencia objetivo";
var cpuGuidance$4 = "Revisa el perfil validado en Modo Escritorio.";
var cpuHelperUnavailable$4 = "El helper CPU protegido no está disponible.";
var cpuLiveClock$4 = "Frecuencia en vivo";
var cpuManual$4 = "Escala manual";
var cpuManualHelp$4 = "Requiere una detección automática de esta frecuencia";
var cpuNeedsDetection$4 = "Ejecuta la detección temporal antes de aplicar o guardar un perfil.";
var cpuOperationFailed$4 = "Falló la operación de CPU.";
var cpuPleaseWait$4 = "Espera un momento · la prueba está ejecutándose";
var cpuScale$4 = "Escala SMU";
var cpuStatusUnavailable$4 = "No se pudo leer el estado protegido de CPU.";
var cpuTarget$4 = "Objetivo";
var cpuTrial$4 = "Detector SMU · límite térmico";
var cpuVerifyAction$4 = "Ejecuta la detección automática para esta frecuencia exacta durante el arranque actual antes de guardarla.";
var cpuVerifyCause$4 = "Falta la evidencia del detector de este arranque o no coincide con la frecuencia y escala solicitadas.";
var cpuVerifyFailed$4 = "No se pudo verificar el resultado de CPU.";
var cpuVidCeiling$4 = "1325 mV es el límite absoluto, no un objetivo recomendado. Upstream recomienda mantenerse por debajo de 1300 mV.";
var cpuVoltage$4 = "VID máximo";
var cuBackendAction$4 = "Prepara UMR en Modo Escritorio y vuelve a sincronizar el mapa CU vivo.";
var cuBackendCause$4 = "UMR, su base de datos GPU o el live manager no coinciden con el stack en ejecución.";
var cuBackendFailed$4 = "El backend de Unidades de Cómputo no está listo.";
var cuCause$4 = "El mapa WGP solicitado y la topología AMDGPU en vivo no coincidieron.";
var cuGuidance$4 = "Actualiza el estado y revisa Diagnóstico CU si se repite.";
var cuOperationFailed$4 = "Falló la operación de CU.";
var current$4 = "ACTUAL";
var details$4 = "Detalles técnicos";
var detected$4 = "control listo";
var diagnosticCode$4 = "Código de diagnóstico";
var disableHighPoints$4 = "Desactivar puntos >2000 MHz";
var disableService$4 = "Desactivar servicio";
var disableServiceHint$4 = "Detiene el gobernador {name} y lo quita del arranque. La GPU queda con las frecuencias del controlador hasta que vuelva a ejecutarse un gobernador.";
var disabled$4 = "Inactivo";
var editProfile$4 = "Editar perfil";
var elapsed$4 = "Tiempo";
var enableHighPoints$4 = "Activar puntos >2000 MHz";
var enableService$4 = "Activar servicio";
var enableServiceHint$4 = "Inicia el gobernador {name} ahora y en cada arranque. Solo puede ejecutarse un gobernador de GPU a la vez.";
var enabled$4 = "Activo";
var error$4 = "No se pudo verificar el cambio";
var estimated$4 = "estimados";
var external$4 = "La topología cambió fuera de Quick Access.";
var fan$4 = "VENTILADOR";
var fanBalanced$4 = "Equilibrado";
var fanBoost$4 = "Intenso";
var fanCause$4 = "El driver NCT, la ruta hwmon, el canal PWM o la verificación de escritura no están disponibles.";
var fanGuidance$4 = "Devuelve el canal a Automático y vuelve a intentarlo.";
var fanOperationFailed$4 = "Falló la operación del ventilador.";
var fanPresets$4 = "Preajustes";
var fanPresetsHint$4 = "Cada preajuste ajusta a la vez los ventiladores del sistema activos, nunca PWM2 ni un conector marcado como bomba. Las velocidades empiezan en 20 %.";
var fanQuiet$4 = "Silencio";
var fanRpmObserved$4 = "RPM observadas";
var fanUnverified$4 = "cableado sin verificar";
var fanWiring$4 = "PWM 2 es el canal predeterminado; confirma el cableado de bomba/ventilador antes de aplicar una velocidad manual.";
var fans$4 = "Ventiladores";
var gameCpuNote$4 = "La CPU mantiene su ajuste actual: su overclock solo es confiable tras una prueba de estrés, que no puede ejecutarse cada vez que abres un juego.";
var gameNoProfile$4 = "Sin perfil: usa tu configuración actual";
var gameNotRunning$4 = "Abre un juego para asignarle su propio perfil de GPU y ventiladores.";
var gameProfileActive$4 = "ACTIVO";
var gameProfileApplied$4 = "Perfil del juego aplicado";
var gameProfileNotApplied$4 = "No se aplicó el perfil del juego";
var gameProfileRestored$4 = "Se restauró tu configuración anterior";
var gameProfileSave$4 = "Guardar para este juego";
var gamesEmpty$4 = "Aún no hay juegos guardados.";
var gddr6Unavailable$4 = "No detectado · aplica primero el parche SMU desde el modo Escritorio.";
var governor$4 = "Gobernador";
var governorConflict$4 = "Cyan y Oberon están activos. Detén uno desde Modo Escritorio.";
var governorMissing$4 = "Activa Cyan u Oberon desde Modo Escritorio.";
var governorService$4 = "Servicio del gobernador";
var gpuAction$4 = "Actualiza el estado de GPU y verifica el governor activo en Modo Escritorio.";
var gpuBusyCause$4 = "La GPU no está en el estado de reposo requerido para este cambio de Oberon.";
var gpuBusyGuidance$4 = "Espera a que la GPU vuelva a 1000 MHz y reintenta.";
var gpuCause$4 = "El governor activo o el estado vivo del hardware no verificó el cambio solicitado.";
var gpuDbusAction$4 = "En Modo Escritorio deja un solo governor activo y espera a que D-Bus indique Conectado.";
var gpuDbusCause$4 = "Cyan está detenido, iniciando, mal configurado o en conflicto con Oberon.";
var gpuDbusFailed$4 = "Los controles del governor de GPU todavía no están listos.";
var gpuLive$4 = "GPU en vivo";
var gpuOperationFailed$4 = "Falló la operación de GPU.";
var gpuRangeAction$4 = "Actualiza y elige uno de los perfiles o puntos seguros de GPU mostrados.";
var gpuRangeCause$4 = "El punto solicitado queda fuera de la tabla segura informada por el governor activo.";
var gpuRangeFailed$4 = "El rango de GPU seleccionado no es compatible ahora.";
var gpuVoltage$4 = "Voltaje";
var helperAction$4 = "Reinstala BC250 Control Center desde Modo Escritorio y repara Quick Access.";
var helperCause$4 = "El helper no existe, no pertenece a root o puede ser modificado por otro usuario.";
var helperFailed$4 = "El helper protegido de BC250 falta o no es seguro.";
var hide$4 = "Ocultar detalles";
var highFrequencyCyanOnly$4 = "Disponible solo con el gobernador Cyan activo.";
var highFrequencyPoints$4 = "Puntos TOML por encima de 2000 MHz";
var highFrequencyPointsHint$4 = "Experimental. No garantiza estabilidad y puede colgar la pantalla o el sistema. Esto solo edita el archivo TOML; no cambia el rango de GPU en vivo.";
var unlockFrequencies$4 = "Desbloquear frecuencias";
var inputVoltage$4 = "Entrada";
var install$4 = "Instalar servicio";
var installExactProfile$4 = "Se instalará exactamente el perfil aplicado y verificado en este arranque.";
var keep$4 = "Conservar objetivo";
var layoutGrid$4 = "Cuadrícula";
var layoutList$4 = "Lista";
var likelyCause$4 = "Causa probable";
var liveRoutingUnchanged$4 = "El ruteo vivo no cambiará.";
var loadingCpu$4 = "Leyendo helper y telemetría de CPU…";
var loadingGpu$4 = "Leyendo estado de la GPU…";
var loadingTopology$4 = "Leyendo topología WGP…";
var manualApplyWarning$4 = "Se prueba con estrés como en escritorio: pasos de 100 MHz hasta la frecuencia detectada con esta escala fija (1–2 min aprox.). Si un paso falla, se restaura el perfil detectado. Vigila la temperatura antes de instalar el servicio.";
var memory$4 = "MEMORIA";
var memoryAndVideo$4 = "Memoria y video";
var mode$4 = "Modo";
var monitoring$4 = "Monitorización";
var more$4 = "Más frecuencias";
var next$4 = "Siguiente paso";
var no$4 = "No";
var oberonBusy$4 = "Espera a que la GPU vuelva a 1000 MHz";
var oberonIdle$4 = "Cambios solo en reposo";
var oberonReady$4 = "Listo para cambiar";
var operationInProgress$4 = "Hay una operación en curso; el estado de GPU/CU se retoma cuando termine.";
var pending$4 = "pendiente";
var perGameProfiles$4 = "Perfiles por juego";
var persistent$4 = "Persistente";
var personalization$4 = "Personalización";
var power$4 = "ENERGÍA";
var profileBalanced$4 = "Equilibrado";
var profileBenchmark$4 = "Benchmark";
var profileGaming$4 = "Juegos";
var profileRecovery$4 = "Recuperación";
var protocolAction$4 = "Repara Quick Access en Modo Escritorio y reinicia Decky Loader.";
var protocolCause$4 = "Solo se actualizó una parte de BC250 Control Center o Decky mantuvo un proceso antiguo del plugin.";
var protocolFailed$4 = "Quick Access y su helper tienen versiones diferentes.";
var ramTotal$4 = "RAM total";
var ramUsed$4 = "RAM usada";
var readOnly$4 = "solo lectura";
var refreshInterval$4 = "Intervalo de actualización";
var refreshIntervalHint$4 = "Controla cada cuánto se actualizan la pestaña Monitorización y los sensores GDDR6. No afecta la velocidad al aplicar un cambio.";
var remove$4 = "Eliminar servicio";
var removeGame$4 = "Quitar";
var restore$4 = "Restaurar estado vivo";
var retryGuidance$4 = "Espera unos segundos y vuelve a intentarlo.";
var runAutomaticFirst$4 = "Ejecuta primero la escala automática";
var safeCuMinimum$4 = "Quick Access mantiene un mínimo seguro de 24 CU.";
var safeRange$4 = "rango validado";
var save$4 = "Guardar selección";
var savedGames$4 = "Juegos guardados";
var sensorLayout$4 = "Diseño de sensores";
var serviceNotInstalled$4 = "No hay ningún servicio de gobernador instalado. Prepara uno desde Modo Escritorio.";
var serviceRemovedBootProfile$4 = "Se elimina el servicio; el perfil detectado se conserva durante este arranque.";
var serviceRunningBoot$4 = "En ejecución · inicia con el sistema";
var serviceRunningNoBoot$4 = "En ejecución · no inicia con el sistema";
var serviceStopped$4 = "Detenido · desactivado al iniciar";
var serviceStoppedBoot$4 = "Detenido · activo al iniciar";
var settingsTab$4 = "Configuración";
var snapshotWarning$4 = "No se pudo actualizar la instantánea CU compartida. Actualiza antes de realizar otro cambio CU.";
var speed$4 = "Velocidad PWM";
var stale$4 = "Datos desactualizados";
var storage$4 = "ALMACENAMIENTO";
var storageTotal$4 = "Total";
var storageUsed$4 = "Usado";
var stressMissing$4 = "Falta la dependencia stress para ejecutar bc250-detect.";
var success$4 = "Cambio verificado";
var swapTotal$4 = "Swap total";
var swapUsed$4 = "Swap usado";
var target$4 = "CU objetivo";
var timeoutAction$4 = "Revisa en Modo Escritorio si sigue un proceso activo o existe un error de servicio.";
var timeoutCause$4 = "Un helper, servicio, lectura del hardware o toolkit externo dejó de responder.";
var timeoutFailed$4 = "La operación superó su límite de tiempo seguro.";
var topologyUnavailable$4 = "Topología WGP no disponible.";
var totalPower$4 = "Potencia total";
var ttmLimit$4 = "Límite TTM";
var unavailable$4 = "no disponible";
var unchanged$4 = "Sin cambios";
var unknownCause$4 = "Quick Access recibió un fallo que todavía no coincide con un componente conocido.";
var usage$4 = "Uso";
var voltageApplyPoints$4 = "Aplicar puntos";
var voltageConfirm$4 = "El gobernador Cyan se reinicia para leer la nueva curva y luego se restaura tu rango de frecuencia actual. Prueba la estabilidad antes de confiar en ella.";
var voltageCustom$4 = "Personalizado";
var voltageDiscard$4 = "Descartar";
var voltageGovernor$4 = "Gobernador";
var voltageHint$4 = "Solo suma voltaje a los puntos desde 2000 MHz. Abajo puedes ajustar un punto en pasos de 5 mV; el valor del gobernador es el mínimo.";
var voltageLab$4 = "Laboratorio de voltaje";
var voltageNeedsCyan$4 = "Inicia el gobernador Cyan para cambiar su curva de voltaje.";
var vramApply$4 = "Aplicar VRAM";
var vramApplyDescription$4 = "Escribe la asignación de VRAM directamente en la CMOS. La velocidad de reloj y los tiempos de memoria no se modifican.";
var vramCurrentSize$4 = "Tamaño actual";
var vramPartition$4 = "PARTICIÓN DE VRAM";
var vramPending$4 = "Cambio pendiente";
var vramRebootRequired$4 = "Se aplica tras el próximo reinicio.";
var vramUnavailable$4 = "La partición de VRAM no está disponible en este sistema.";
var vrmUnavailable$4 = "No detectado · revisa la guía del sensor de alimentación.";
var yes$4 = "Sí";
var serviceStarting$4 = "Arrancando o fallando al arrancar · reintentando";
var governorStopped$4 = "El servicio del governor no está en ejecución. Usa Activar servicio abajo.";
var governorUnresponsive$4 = "Cyan no responde (la lectura de uso \"process\" lo bloquea con un juego abierto). Los controles de rango fallarán hasta que responda; cambia Lectura de uso a busy-flag.";
var compatStaged$4 = "Cyan no está en ejecución: el cambio se guarda y Cyan se reinicia con él (si está habilitado) o lo usará en su próximo arranque.";
var cpuPresetBoardAverage$4 = "Placa promedio";
var cpuPresetMidPoint$4 = "Punto medio";
var cpuPresetSafeMaximum$4 = "Máximo seguro";
var cuKernelManaged$4 = "El kernel BC-250 gestiona las Compute Units (bc250_cc_write_mode=3) y las desbloqueó todas al arrancar. Esta pestaña es de solo lectura; desactiva el desbloqueo por kernel en Modo Escritorio para cambiar el enrutado.";
var cpuMonitorApplying$4 = "Espera un momento: se está aplicando y probando el OC de CPU a {target} MHz. Vigila las temperaturas mientras dura.";
var cpuCoreLabel$4 = "Núcleo";
var cpuCoreLocked$4 = "Bloqueado";
var cpuCoresSummary$4 = "{active}/{total} núcleos · {threads} hilos";
var cpuNow$4 = "Frecuencia actual";
var cpuTemperature$4 = "Temperatura";
var cpuOcTitle$4 = "Overclock";
var cpuEstimatedVid$4 = "VID estimado";
var cpuOnBoot$4 = "Aplicado al arrancar";
var cpuModeBoot$4 = "Servicio de arranque";
var cpuThermalLimit$4 = "Límite térmico";
var gpuDetails$4 = "Detalles";
var gpuActiveRange$4 = "Rango activo";
var gpuValidatedRange$4 = "Rango validado";
var gpuMemoryClock$4 = "Reloj de memoria";
var gpuSocClock$4 = "Reloj del SoC";
var gpuFabricClock$4 = "Reloj de fabric";
var gddr6Monitoring$4 = "Monitoreo de GDDR6";
var gddr6MonitoringHint$4 = "Lee la temperatura de cada chip de memoria a través de la SMU mientras esté encendido, 10 minutos como máximo; luego se apaga solo, como en la app de escritorio. La SMU la comparten el governor de GPU y el OC de CPU.";
var gddr6Off$4 = "Monitoreo apagado";
var gddr6LiveButton$4 = "Monitorizar en vivo";
var gddr6LiveLeft$4 = "En vivo · quedan {minutes} min";
var gddr6PatchButton$4 = "Aplicar parche GDDR6 (este arranque)";
var gddr6PatchTitle$4 = "¿Aplicar el parche de temperatura GDDR6?";
var gddr6PatchConfirm$4 = "Escribe en la SMU el parche revisado de bc250-memory-temperature para poder leer las temperaturas de la memoria, hasta el próximo reinicio. Es ingeniería inversa y, según su propio autor, no está totalmente verificado: un estado incorrecto podría alterar el tráfico de la GDDR6 y causar inestabilidad o un cuelgue. Solo para firmware P3.0; espera si el governor de GPU está arrancando.";
var gddr6PatchOk$4 = "Aplicar parche";
var gddr6PatchInactive$4 = "El parche GDDR6 no está aplicado en este arranque.";
var gddr6Patching$4 = "Aplicando el parche GDDR6…";
var memoryMonitoring$4 = "Monitoreo de memoria";
var ttmTitle$4 = "LÍMITE DE MEMORIA GPU";
var ttmHelp$4 = "Cuánta memoria del sistema puede usar la GPU además de su VRAM (GTT). Los juegos que se quedan sin VRAM la usan.";
var ttmNow$4 = "GTT ahora";
var ttmNextBoot$4 = "Próximo arranque";
var ttmKernelDefault$4 = "Valor del kernel";
var ttmSetElsewhereShort$4 = "fijado por otro";
var ttmSetElsewhere$4 = "Este límite se fijó fuera de Control Center y se deja como está.";
var ttmReading$4 = "Leyendo el límite de memoria GPU…";
var ttmUnavailable$4 = "En este sistema no se puede fijar el límite de memoria GPU.";
var ttmApply$4 = "Aplicar límite";
var ttmApplyDescription$4 = "Se guarda como argumento de arranque del kernel, el mismo que usa la aplicación de escritorio. En Bazzite, rpm-ostree crea un nuevo despliegue y puede tardar un minuto.";
var ttmGttOverride$4 = "amdgpu.gttsize={value} está fijado y anula este límite; quítalo primero.";
var ttmLegacy$4 = "Una versión anterior de Control Center vuelve a aplicar un límite en cada arranque; aplica o restaura una vez para pasarlo al argumento de arranque.";
var ttmVramPending$4 = "Hay un nuevo tamaño de VRAM pendiente: el próximo arranque tendrá {size} de memoria del sistema, así que no se ofrecen límites mayores.";
var vramTtmConflict$4 = "El límite de memoria GPU fijado para el próximo arranque ({limit}) es mayor que los {size} de memoria del sistema que deja este tamaño de VRAM. Bájalo después.";
var ttmFailed$4 = "No se pudo cambiar el límite de memoria GPU.";
var ttmCause$4 = "Este sistema no puede conservar el argumento de arranque, otra herramienta ya fijó el límite, o el gestor de arranque o rpm-ostree rechazó el cambio.";
var ttmAction$4 = "Lee el motivo bajo Límite de memoria GPU y vuelve a intentar cuando el gestor de arranque o rpm-ostree esté libre.";
var gpuResets$4 = "Reinicios de GPU";
var gpuResetsNone$4 = "Ninguno desde el arranque";
var gpuResetsHint$4 = "El registro del kernel muestra que la GPU se colgó desde que arrancó el equipo. Los detalles están en GPU › Detalles.";
var privilegeFailed$4 = "Quick Access no se está ejecutando con permisos de root.";
var privilegeAction$4 = "Reinicia Decky Loader; si se repite, reinstala Quick Access desde Modo Escritorio.";
var contextFailed$4 = "Este sistema no puede ejecutar Quick Access.";
var contextAction$4 = "Usa BC250 Control Center en Modo Escritorio en este sistema.";
var hardwareFailed$4 = "No se detectó el hardware BC-250.";
var hardwareAction$4 = "Reinicia con el kernel BC250 y comprueba que la GPU (1002:13fe) aparece.";
var requestFailed$4 = "El panel pidió un valor que no se ofrece.";
var requestAction$4 = "Cierra y vuelve a abrir Quick Access, y elige uno de los valores mostrados.";
var internalFailed$4 = "El helper se detuvo de forma inesperada.";
var internalAction$4 = "Inténtalo una vez más; si se repite, copia los detalles para soporte.";
var backendFailed$4 = "El backend del plugin tuvo un error inesperado.";
var noResponseFailed$4 = "El backend del plugin no respondió.";
var noResponseAction$4 = "Cierra y vuelve a abrir Quick Access; si se repite, reinicia Decky Loader.";
var gpuServiceFailed$4 = "El servicio del gobernador de GPU no cambió.";
var gpuServiceAction$4 = "En Modo Escritorio, deja un solo gobernador activado y revisa el estado de su servicio.";
var gpuConflictFailed$4 = "Cyan y Oberon están activos a la vez.";
var gpuVerifyFailed$4 = "La GPU no confirmó el cambio.";
var gpuVoltageFailed$4 = "La curva de voltaje de la GPU no se cambió.";
var gpuBusyFailed$4 = "La GPU no está en reposo.";
var cuKernelFailed$4 = "El kernel gestiona las Compute Units.";
var cuKernelAction$4 = "Desactiva el desbloqueo de CU del kernel en Modo Escritorio para cambiar el enrutado aquí.";
var fanExternalFailed$4 = "El ventilador está cedido a otro programa.";
var fanExternalAction$4 = "Primero recupera el control en la página Ventiladores del escritorio.";
var cpuServiceFailed$4 = "El servicio de arranque de la CPU no cambió.";
var cpuServiceAction$4 = "Instálalo solo después de que el perfil exacto pase su prueba en vivo en este arranque.";
var vramFailed$4 = "No se pudo cambiar el tamaño de VRAM.";
var vramAction$4 = "Elige uno de los tamaños ofrecidos; si se repite, aplícalo desde Modo Escritorio.";
var gddr6Failed$4 = "No se aplicó el parche de temperatura GDDR6.";
var gddr6Action$4 = "Necesita firmware P3.0 y un gobernador de GPU que ya haya terminado de arrancar.";
var gameProfilesFailed$4 = "No se guardó el perfil por juego.";
var gameProfilesAction$4 = "Quita un juego que ya no uses y vuelve a guardar.";
var desktopCode$4 = "Código de escritorio";
var exitStatus$4 = "Estado de salida";
var copyDetails$4 = "Copiar detalles";
var copied$4 = "Detalles copiados";
var copyFailed$4 = "Copiar no está disponible aquí";
var pythonAction$4 = "El helper necesita Python 3.11 o posterior; actualiza el sistema y reinstala desde Modo Escritorio.";
var fanModeFirmware$4 = "BIOS";
var fanModeFixed$4 = "Fija";
var fanModeCurve$4 = "Curva";
var fanModeMix$4 = "Mezcla";
var fanPump$4 = "Bomba";
var fanStopped$4 = "Ventilador detenido";
var fanServiceDrives$4 = "El servicio de ventiladores del escritorio controla este conector. Una velocidad que pongas aquí lo pausa hasta que lo reanudes.";
var fanPumpFloor$4 = "Este conector mueve una bomba: nunca baja del 30 %.";
var fanResume$4 = "Reanudar servicio de ventiladores";
var sleepTab$4 = "Suspensión";
var sleepTitle$4 = "SUSPENSIÓN NATIVA";
var sleepStatus$4 = "ESTADO DEL ARRANQUE";
var sleepMode$4 = "MODO DEL BOTÓN SUSPENDER";
var sleepPowerOff$4 = "COMPORTAMIENTO AL APAGAR";
var sleepHibernateDisk$4 = "APAGADO DE HIBERNACIÓN S4";
var sleepActions$4 = "ACCIONES RÁPIDAS";
var sleepNotInstalled$4 = "bc250-native-sleep no está instalado";
var sleepInstallHint$4 = "Instálalo desde BC250 Control Center → Ajustes adicionales → Compatibilidad → Sistema.";
var sleepLoading$4 = "Comprobando bc250-native-sleep…";
var sleepModeS3$4 = "S3";
var sleepModeS4$4 = "S4";
var sleepModePause$4 = "Pausa";
var sleepDescS3$4 = "ACPI S3 (~10 W): se suspende en menos de 1 s y se reanuda en unos 6–15 s. Conserva el juego y la sesión.";
var sleepDescS4$4 = "Hibernación S4 (~5,5 W): guarda la RAM en disco y apaga el equipo. Conserva todos los núcleos desbloqueados.";
var sleepDescPause$4 = "Pausa rápida: congela el juego (SIGSTOP), silencia el audio, pone el televisor en espera y reduce la velocidad de los ventiladores (protección a 65 °C). Reanudación instantánea con todos los núcleos.";
var sleepUnlockedWarn$4 = "Con 8 núcleos desbloqueados, S3 vuelve con 6 hasta el próximo reinicio. Usa S4 o Pausa rápida para mantener los 8.";
var sleepShutdownDefault$4 = "Normal";
var sleepShutdownWake$4 = "Activación por USB";
var sleepShutdownDefaultDesc$4 = "Apagado S5 normal con GPE desactivado (evita encendidos espontáneos).";
var sleepShutdownWakeDesc$4 = "Usa S4 con zram (~5 W). Puedes encender la placa con un mando con cable o un receptor de 2,4 GHz en un puerto azul USB 3.0.";
var sleepDiskPlatform$4 = "Plataforma";
var sleepDiskShutdown$4 = "Apagado";
var sleepDiskDesc$4 = "Elige «Apagado» si el modo «Plataforma» de ACPI deja encendidos los ventiladores o los LED tras hibernar.";
var sleepNow$4 = "Suspender";
var sleepHibernateNow$4 = "Hibernar (S4)";
var sleepPauseNow$4 = "Pausa rápida";
var sleepResumeNow$4 = "Reanudar pausa";
var sleepReady$4 = "Listo";
var sleepOff$4 = "Inactivo";
var sleepThreads$4 = "Hilos de CPU";
var sleepModule$4 = "Módulo bc250_pm";
var es419 = {
	sleepDiskStorage: sleepDiskStorage$4,
	sleepEightCores: sleepEightCores$4,
	sleepInstant: sleepInstant$4,
	sleepHibernateStatus: sleepHibernateStatus$4,
	waitingForSample: waitingForSample$4,
	accentBlue: accentBlue$4,
	accentColor: accentColor$4,
	accentCyan: accentCyan$4,
	accentGreen: accentGreen$4,
	accentOrange: accentOrange$4,
	accentPurple: accentPurple$4,
	accentWhite: accentWhite$4,
	aceHint: aceHint$4,
	aceInUse: aceInUse$4,
	aceMeasuring: aceMeasuring$4,
	advanced: advanced$4,
	allSensors: allSensors$4,
	apply: apply$4,
	applyAutomatically: applyAutomatically$4,
	applyChanges: applyChanges$4,
	assignProfile: assignProfile$4,
	automatic: automatic$4,
	automaticApplyWarning: automaticApplyWarning$4,
	board: board$4,
	boardSetup: boardSetup$4,
	busyAction: busyAction$4,
	busyCause: busyCause$4,
	busyFailed: busyFailed$4,
	cancel: cancel$4,
	channel: channel$4,
	close: close$4,
	compatApply: compatApply$4,
	compatConfirm: compatConfirm$4,
	compatFixFrequency: compatFixFrequency$4,
	compatFixMetrics: compatFixMetrics$4,
	compatHint: compatHint$4,
	compatNeedsCyan: compatNeedsCyan$4,
	compatProcessWarning: compatProcessWarning$4,
	compatSetMethod: compatSetMethod$4,
	compatTitle: compatTitle$4,
	compatTemperature: compatTemperature$4,
	compatUsage: compatUsage$4,
	compute: compute$4,
	controller: controller$4,
	cpuApplyAuto: cpuApplyAuto$4,
	cpuApplyManual: cpuApplyManual$4,
	cpuApplying: cpuApplying$4,
	cpuCause: cpuCause$4,
	cpuDetectHelp: cpuDetectHelp$4,
	cpuDetected: cpuDetected$4,
	cpuFrequency: cpuFrequency$4,
	cpuGuidance: cpuGuidance$4,
	cpuHelperUnavailable: cpuHelperUnavailable$4,
	cpuLiveClock: cpuLiveClock$4,
	cpuManual: cpuManual$4,
	cpuManualHelp: cpuManualHelp$4,
	cpuNeedsDetection: cpuNeedsDetection$4,
	cpuOperationFailed: cpuOperationFailed$4,
	cpuPleaseWait: cpuPleaseWait$4,
	cpuScale: cpuScale$4,
	cpuStatusUnavailable: cpuStatusUnavailable$4,
	cpuTarget: cpuTarget$4,
	cpuTrial: cpuTrial$4,
	cpuVerifyAction: cpuVerifyAction$4,
	cpuVerifyCause: cpuVerifyCause$4,
	cpuVerifyFailed: cpuVerifyFailed$4,
	cpuVidCeiling: cpuVidCeiling$4,
	cpuVoltage: cpuVoltage$4,
	cuBackendAction: cuBackendAction$4,
	cuBackendCause: cuBackendCause$4,
	cuBackendFailed: cuBackendFailed$4,
	cuCause: cuCause$4,
	cuGuidance: cuGuidance$4,
	cuOperationFailed: cuOperationFailed$4,
	current: current$4,
	details: details$4,
	detected: detected$4,
	diagnosticCode: diagnosticCode$4,
	disableHighPoints: disableHighPoints$4,
	disableService: disableService$4,
	disableServiceHint: disableServiceHint$4,
	disabled: disabled$4,
	editProfile: editProfile$4,
	elapsed: elapsed$4,
	enableHighPoints: enableHighPoints$4,
	enableService: enableService$4,
	enableServiceHint: enableServiceHint$4,
	enabled: enabled$4,
	error: error$4,
	estimated: estimated$4,
	external: external$4,
	fan: fan$4,
	fanBalanced: fanBalanced$4,
	fanBoost: fanBoost$4,
	fanCause: fanCause$4,
	fanGuidance: fanGuidance$4,
	fanOperationFailed: fanOperationFailed$4,
	fanPresets: fanPresets$4,
	fanPresetsHint: fanPresetsHint$4,
	fanQuiet: fanQuiet$4,
	fanRpmObserved: fanRpmObserved$4,
	fanUnverified: fanUnverified$4,
	fanWiring: fanWiring$4,
	fans: fans$4,
	gameCpuNote: gameCpuNote$4,
	gameNoProfile: gameNoProfile$4,
	gameNotRunning: gameNotRunning$4,
	gameProfileActive: gameProfileActive$4,
	gameProfileApplied: gameProfileApplied$4,
	gameProfileNotApplied: gameProfileNotApplied$4,
	gameProfileRestored: gameProfileRestored$4,
	gameProfileSave: gameProfileSave$4,
	gamesEmpty: gamesEmpty$4,
	gddr6Unavailable: gddr6Unavailable$4,
	governor: governor$4,
	governorConflict: governorConflict$4,
	governorMissing: governorMissing$4,
	governorService: governorService$4,
	gpuAction: gpuAction$4,
	gpuBusyCause: gpuBusyCause$4,
	gpuBusyGuidance: gpuBusyGuidance$4,
	gpuCause: gpuCause$4,
	gpuDbusAction: gpuDbusAction$4,
	gpuDbusCause: gpuDbusCause$4,
	gpuDbusFailed: gpuDbusFailed$4,
	gpuLive: gpuLive$4,
	gpuOperationFailed: gpuOperationFailed$4,
	gpuRangeAction: gpuRangeAction$4,
	gpuRangeCause: gpuRangeCause$4,
	gpuRangeFailed: gpuRangeFailed$4,
	gpuVoltage: gpuVoltage$4,
	helperAction: helperAction$4,
	helperCause: helperCause$4,
	helperFailed: helperFailed$4,
	hide: hide$4,
	highFrequencyCyanOnly: highFrequencyCyanOnly$4,
	highFrequencyPoints: highFrequencyPoints$4,
	highFrequencyPointsHint: highFrequencyPointsHint$4,
	unlockFrequencies: unlockFrequencies$4,
	inputVoltage: inputVoltage$4,
	install: install$4,
	installExactProfile: installExactProfile$4,
	keep: keep$4,
	layoutGrid: layoutGrid$4,
	layoutList: layoutList$4,
	likelyCause: likelyCause$4,
	liveRoutingUnchanged: liveRoutingUnchanged$4,
	loadingCpu: loadingCpu$4,
	loadingGpu: loadingGpu$4,
	loadingTopology: loadingTopology$4,
	manualApplyWarning: manualApplyWarning$4,
	memory: memory$4,
	memoryAndVideo: memoryAndVideo$4,
	mode: mode$4,
	monitoring: monitoring$4,
	more: more$4,
	next: next$4,
	no: no$4,
	oberonBusy: oberonBusy$4,
	oberonIdle: oberonIdle$4,
	oberonReady: oberonReady$4,
	operationInProgress: operationInProgress$4,
	pending: pending$4,
	perGameProfiles: perGameProfiles$4,
	persistent: persistent$4,
	personalization: personalization$4,
	power: power$4,
	profileBalanced: profileBalanced$4,
	profileBenchmark: profileBenchmark$4,
	profileGaming: profileGaming$4,
	profileRecovery: profileRecovery$4,
	protocolAction: protocolAction$4,
	protocolCause: protocolCause$4,
	protocolFailed: protocolFailed$4,
	ramTotal: ramTotal$4,
	ramUsed: ramUsed$4,
	readOnly: readOnly$4,
	refreshInterval: refreshInterval$4,
	refreshIntervalHint: refreshIntervalHint$4,
	remove: remove$4,
	removeGame: removeGame$4,
	restore: restore$4,
	retryGuidance: retryGuidance$4,
	runAutomaticFirst: runAutomaticFirst$4,
	safeCuMinimum: safeCuMinimum$4,
	safeRange: safeRange$4,
	save: save$4,
	savedGames: savedGames$4,
	sensorLayout: sensorLayout$4,
	serviceNotInstalled: serviceNotInstalled$4,
	serviceRemovedBootProfile: serviceRemovedBootProfile$4,
	serviceRunningBoot: serviceRunningBoot$4,
	serviceRunningNoBoot: serviceRunningNoBoot$4,
	serviceStopped: serviceStopped$4,
	serviceStoppedBoot: serviceStoppedBoot$4,
	settingsTab: settingsTab$4,
	snapshotWarning: snapshotWarning$4,
	speed: speed$4,
	stale: stale$4,
	storage: storage$4,
	storageTotal: storageTotal$4,
	storageUsed: storageUsed$4,
	stressMissing: stressMissing$4,
	success: success$4,
	swapTotal: swapTotal$4,
	swapUsed: swapUsed$4,
	target: target$4,
	timeoutAction: timeoutAction$4,
	timeoutCause: timeoutCause$4,
	timeoutFailed: timeoutFailed$4,
	topologyUnavailable: topologyUnavailable$4,
	totalPower: totalPower$4,
	ttmLimit: ttmLimit$4,
	unavailable: unavailable$4,
	unchanged: unchanged$4,
	unknownCause: unknownCause$4,
	usage: usage$4,
	voltageApplyPoints: voltageApplyPoints$4,
	voltageConfirm: voltageConfirm$4,
	voltageCustom: voltageCustom$4,
	voltageDiscard: voltageDiscard$4,
	voltageGovernor: voltageGovernor$4,
	voltageHint: voltageHint$4,
	voltageLab: voltageLab$4,
	voltageNeedsCyan: voltageNeedsCyan$4,
	vramApply: vramApply$4,
	vramApplyDescription: vramApplyDescription$4,
	vramCurrentSize: vramCurrentSize$4,
	vramPartition: vramPartition$4,
	vramPending: vramPending$4,
	vramRebootRequired: vramRebootRequired$4,
	vramUnavailable: vramUnavailable$4,
	vrmUnavailable: vrmUnavailable$4,
	yes: yes$4,
	serviceStarting: serviceStarting$4,
	governorStopped: governorStopped$4,
	governorUnresponsive: governorUnresponsive$4,
	compatStaged: compatStaged$4,
	cpuPresetBoardAverage: cpuPresetBoardAverage$4,
	cpuPresetMidPoint: cpuPresetMidPoint$4,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$4,
	cuKernelManaged: cuKernelManaged$4,
	cpuMonitorApplying: cpuMonitorApplying$4,
	cpuCoreLabel: cpuCoreLabel$4,
	cpuCoreLocked: cpuCoreLocked$4,
	cpuCoresSummary: cpuCoresSummary$4,
	cpuNow: cpuNow$4,
	cpuTemperature: cpuTemperature$4,
	cpuOcTitle: cpuOcTitle$4,
	cpuEstimatedVid: cpuEstimatedVid$4,
	cpuOnBoot: cpuOnBoot$4,
	cpuModeBoot: cpuModeBoot$4,
	cpuThermalLimit: cpuThermalLimit$4,
	gpuDetails: gpuDetails$4,
	gpuActiveRange: gpuActiveRange$4,
	gpuValidatedRange: gpuValidatedRange$4,
	gpuMemoryClock: gpuMemoryClock$4,
	gpuSocClock: gpuSocClock$4,
	gpuFabricClock: gpuFabricClock$4,
	gddr6Monitoring: gddr6Monitoring$4,
	gddr6MonitoringHint: gddr6MonitoringHint$4,
	gddr6Off: gddr6Off$4,
	gddr6LiveButton: gddr6LiveButton$4,
	gddr6LiveLeft: gddr6LiveLeft$4,
	gddr6PatchButton: gddr6PatchButton$4,
	gddr6PatchTitle: gddr6PatchTitle$4,
	gddr6PatchConfirm: gddr6PatchConfirm$4,
	gddr6PatchOk: gddr6PatchOk$4,
	gddr6PatchInactive: gddr6PatchInactive$4,
	gddr6Patching: gddr6Patching$4,
	memoryMonitoring: memoryMonitoring$4,
	ttmTitle: ttmTitle$4,
	ttmHelp: ttmHelp$4,
	ttmNow: ttmNow$4,
	ttmNextBoot: ttmNextBoot$4,
	ttmKernelDefault: ttmKernelDefault$4,
	ttmSetElsewhereShort: ttmSetElsewhereShort$4,
	ttmSetElsewhere: ttmSetElsewhere$4,
	ttmReading: ttmReading$4,
	ttmUnavailable: ttmUnavailable$4,
	ttmApply: ttmApply$4,
	ttmApplyDescription: ttmApplyDescription$4,
	ttmGttOverride: ttmGttOverride$4,
	ttmLegacy: ttmLegacy$4,
	ttmVramPending: ttmVramPending$4,
	vramTtmConflict: vramTtmConflict$4,
	ttmFailed: ttmFailed$4,
	ttmCause: ttmCause$4,
	ttmAction: ttmAction$4,
	gpuResets: gpuResets$4,
	gpuResetsNone: gpuResetsNone$4,
	gpuResetsHint: gpuResetsHint$4,
	privilegeFailed: privilegeFailed$4,
	privilegeAction: privilegeAction$4,
	contextFailed: contextFailed$4,
	contextAction: contextAction$4,
	hardwareFailed: hardwareFailed$4,
	hardwareAction: hardwareAction$4,
	requestFailed: requestFailed$4,
	requestAction: requestAction$4,
	internalFailed: internalFailed$4,
	internalAction: internalAction$4,
	backendFailed: backendFailed$4,
	noResponseFailed: noResponseFailed$4,
	noResponseAction: noResponseAction$4,
	gpuServiceFailed: gpuServiceFailed$4,
	gpuServiceAction: gpuServiceAction$4,
	gpuConflictFailed: gpuConflictFailed$4,
	gpuVerifyFailed: gpuVerifyFailed$4,
	gpuVoltageFailed: gpuVoltageFailed$4,
	gpuBusyFailed: gpuBusyFailed$4,
	cuKernelFailed: cuKernelFailed$4,
	cuKernelAction: cuKernelAction$4,
	fanExternalFailed: fanExternalFailed$4,
	fanExternalAction: fanExternalAction$4,
	cpuServiceFailed: cpuServiceFailed$4,
	cpuServiceAction: cpuServiceAction$4,
	vramFailed: vramFailed$4,
	vramAction: vramAction$4,
	gddr6Failed: gddr6Failed$4,
	gddr6Action: gddr6Action$4,
	gameProfilesFailed: gameProfilesFailed$4,
	gameProfilesAction: gameProfilesAction$4,
	desktopCode: desktopCode$4,
	exitStatus: exitStatus$4,
	copyDetails: copyDetails$4,
	copied: copied$4,
	copyFailed: copyFailed$4,
	pythonAction: pythonAction$4,
	fanModeFirmware: fanModeFirmware$4,
	fanModeFixed: fanModeFixed$4,
	fanModeCurve: fanModeCurve$4,
	fanModeMix: fanModeMix$4,
	fanPump: fanPump$4,
	fanStopped: fanStopped$4,
	fanServiceDrives: fanServiceDrives$4,
	fanPumpFloor: fanPumpFloor$4,
	fanResume: fanResume$4,
	sleepTab: sleepTab$4,
	sleepTitle: sleepTitle$4,
	sleepStatus: sleepStatus$4,
	sleepMode: sleepMode$4,
	sleepPowerOff: sleepPowerOff$4,
	sleepHibernateDisk: sleepHibernateDisk$4,
	sleepActions: sleepActions$4,
	sleepNotInstalled: sleepNotInstalled$4,
	sleepInstallHint: sleepInstallHint$4,
	sleepLoading: sleepLoading$4,
	sleepModeS3: sleepModeS3$4,
	sleepModeS4: sleepModeS4$4,
	sleepModePause: sleepModePause$4,
	sleepDescS3: sleepDescS3$4,
	sleepDescS4: sleepDescS4$4,
	sleepDescPause: sleepDescPause$4,
	sleepUnlockedWarn: sleepUnlockedWarn$4,
	sleepShutdownDefault: sleepShutdownDefault$4,
	sleepShutdownWake: sleepShutdownWake$4,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$4,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$4,
	sleepDiskPlatform: sleepDiskPlatform$4,
	sleepDiskShutdown: sleepDiskShutdown$4,
	sleepDiskDesc: sleepDiskDesc$4,
	sleepNow: sleepNow$4,
	sleepHibernateNow: sleepHibernateNow$4,
	sleepPauseNow: sleepPauseNow$4,
	sleepResumeNow: sleepResumeNow$4,
	sleepReady: sleepReady$4,
	sleepOff: sleepOff$4,
	sleepThreads: sleepThreads$4,
	sleepModule: sleepModule$4
};

var sleepDiskStorage$3 = "Na dysk";
var sleepEightCores$3 = "8 rdzeni";
var sleepInstant$3 = "Natychmiast";
var sleepHibernateStatus$3 = "Hibernacja S4";
var waitingForSample$3 = "Oczekiwanie na odczyt";
var accentBlue$3 = "Niebieski";
var accentColor$3 = "Kolor akcentu";
var accentCyan$3 = "Cyjan";
var accentGreen$3 = "Zielony";
var accentOrange$3 = "Pomarańczowy";
var accentPurple$3 = "Fioletowy";
var accentWhite$3 = "Biały";
var aceHint$3 = "Czas na kolejkach obliczeniowych, odczytany z amdgpu dla każdego sterownika: Mesa od MastaG (async compute domyślnie włączony) lub GFX1013 z aplikacji. Rośnie tylko, gdy gra naprawdę używa async compute.";
var aceInUse$3 = "Async compute (ACE) w użyciu";
var aceMeasuring$3 = "Pomiar…";
var advanced$3 = "Zaawansowane";
var allSensors$3 = "Wszystko";
var apply$3 = "Zastosuj";
var applyAutomatically$3 = "Stosuj po uruchomieniu gry";
var applyChanges$3 = "Zastosuj zmiany";
var assignProfile$3 = "Przypisz profil";
var automatic$3 = "Automatyczny";
var automaticApplyWarning$3 = "bc250-detect przetestuje CPU pod obciążeniem, obliczy skalę i zastosuje tylko znaleziony wynik. Monitoruj temperaturę i stabilność.";
var board$3 = "Płyta";
var boardSetup$3 = "Konfiguracja płyty";
var busyAction$3 = "Poczekaj na zakończenie bieżącej operacji, odśwież i spróbuj jeszcze raz.";
var busyCause$3 = "Poprzednie naciśnięcie, przepływ pracy na komputerze stacjonarnym lub zewnętrzny zestaw narzędzi nadal powodują blokadę sprzętową.";
var busyFailed$3 = "Inna operacja BC250 jest nadal wykonywana.";
var cancel$3 = "Anuluj";
var channel$3 = "Kanał PWM";
var close$3 = "Odrzuć";
var compatApply$3 = "Zastosuj kompatybilność";
var compatConfirm$3 = "Cyan uruchomi się ponownie, aby to zastosować. Jeśli odpowiadał, bieżący zakres częstotliwości zostanie przywrócony.";
var compatFixFrequency$3 = "Napraw częstotliwości";
var compatFixMetrics$3 = "Napraw metryki";
var compatHint$3 = "Dotykaj tego tylko wtedy, gdy odczyty powyżej wyglądają źle.";
var compatNeedsCyan$3 = "Zainstaluj Cyan (lub zatrzymaj Oberon) w trybie pulpitu, aby to zmienić.";
var compatProcessWarning$3 = "Odczyt process przechodzi przez każdy otwarty plik każdego programu. Gdy gra jest otwarta, Cyan przestaje odpowiadać: zakres, punkty +2000 MHz i laboratorium napięcia nie działają, dopóki gra się nie zamknie. busy-flag jest ustawieniem domyślnym.";
var compatSetMethod$3 = "Metoda governora";
var compatTitle$3 = "Zgodność";
var compatTemperature$3 = "Odczyt temperatury";
var compatUsage$3 = "Odczyt użycia";
var compute$3 = "JEDNOSTKI OBLICZENIOWE";
var controller$3 = "Kontroler";
var cpuApplyAuto$3 = "Zastosuj OC · automatyczna skala";
var cpuApplyManual$3 = "Zastosuj OC · skala ręczna";
var cpuApplying$3 = "Stosowanie podkręcania CPU";
var cpuCause$3 = "Detektor, zależność od stresu, pomocnik SMU lub wybrany profil nie zakończyły się pomyślnie.";
var cpuDetectHelp$3 = "Kalibruje pod obciążeniem i stosuje dokładny wynik";
var cpuDetected$3 = "Wykryta konfiguracja";
var cpuFrequency$3 = "Częstotliwość docelowa";
var cpuGuidance$3 = "Przejrzyj zatwierdzony profil w trybie pulpitu.";
var cpuHelperUnavailable$3 = "Chroniony moduł pomocniczy CPU jest niedostępny.";
var cpuLiveClock$3 = "Częstotliwość na żywo";
var cpuManual$3 = "Skala ręczna";
var cpuManualHelp$3 = "Wymaga automatycznego wykrywania przy tej częstotliwości";
var cpuNeedsDetection$3 = "Uruchom tymczasowe wykrywanie przed zastosowaniem lub zapisaniem profilu.";
var cpuOperationFailed$3 = "Operacja CPU nie powiodła się.";
var cpuPleaseWait$3 = "Proszę czekać · test trwa";
var cpuScale$3 = "Skala SMU";
var cpuStatusUnavailable$3 = "Nie można odczytać chronionego stanu CPU.";
var cpuTarget$3 = "Cel";
var cpuTrial$3 = "Detektor SMU · ograniczenie termiczne";
var cpuVerifyAction$3 = "Uruchom automatyczne wykrywanie dokładnie tej częstotliwości w bieżącym rozruchu przed jego zapisaniem.";
var cpuVerifyCause$3 = "Brak dowodów wykrywacza tego samego rozruchu lub nie odpowiadają one żądanej częstotliwości i skali.";
var cpuVerifyFailed$3 = "Nie można zweryfikować wyniku CPU.";
var cpuVidCeiling$3 = "1325 mV to absolutny pułap, a nie zalecany cel. Upstream zaleca pozostawanie poniżej 1300 mV.";
var cpuVoltage$3 = "Maksymalny VID";
var cuBackendAction$3 = "Przygotuj UMR w trybie pulpitu, a następnie ponownie zsynchronizuj aktualną mapę CU.";
var cuBackendCause$3 = "UMR, jego baza danych GPU lub menedżer na żywo nie pasują do działającego stosu.";
var cuBackendFailed$3 = "Zaplecze jednostek obliczeniowych nie jest gotowe.";
var cuCause$3 = "Żądana mapa WGP i działająca topologia AMDGPU nie są zgodne.";
var cuGuidance$3 = "Odśwież i przejrzyj diagnostykę CU, jeśli będzie się powtarzać.";
var cuOperationFailed$3 = "Operacja CU nie powiodła się.";
var current$3 = "AKTUALNE";
var details$3 = "Szczegóły techniczne";
var detected$3 = "kontrola gotowa";
var diagnosticCode$3 = "Kod diagnostyczny";
var disableHighPoints$3 = "Wyłącz punkty >2000 MHz";
var disableService$3 = "Wyłącz usługę";
var disableServiceHint$3 = "Zatrzymuje regulator {name} i usuwa go z autostartu. GPU pracuje na zegarach sterownika, dopóki regulator znów nie zadziała.";
var disabled$3 = "Wyłączony";
var editProfile$3 = "Edytuj profil";
var elapsed$3 = "Upłynął";
var enableHighPoints$3 = "Włącz punkty >2000 MHz";
var enableService$3 = "Włącz usługę";
var enableServiceHint$3 = "Uruchamia regulator {name} teraz i przy każdym starcie. Naraz może działać tylko jeden regulator GPU.";
var enabled$3 = "Włączony";
var error$3 = "Nie udało się zweryfikować zmiany";
var estimated$3 = "szacunkowy";
var external$3 = "Topologia zmieniona poza Szybkim dostępem.";
var fan$3 = "FAN";
var fanBalanced$3 = "Zrównoważony";
var fanBoost$3 = "Wzmocniony";
var fanCause$3 = "Sterownik NCT, trasa hwmon, kanał PWM lub funkcja odczytu zapisu są niedostępne.";
var fanGuidance$3 = "Przywróć kanał do trybu automatycznego i spróbuj ponownie.";
var fanOperationFailed$3 = "Działanie wentylatora nie powiodło się.";
var fanPresets$3 = "Ustawienia wstępne";
var fanPresetsHint$3 = "Każde ustawienie ustawia razem aktywne wentylatory systemowe, nigdy PWM2 ani złącza oznaczonego jako pompa. Prędkości zaczynają się od 20 %.";
var fanQuiet$3 = "Cichy";
var fanRpmObserved$3 = "RPMzauważony";
var fanUnverified$3 = "okablowanie niezweryfikowane";
var fanWiring$3 = "PWM 2 jest kanałem domyślnym; przed zastosowaniem ręcznej prędkości sprawdź okablowanie pompy/wentylatora.";
var fans$3 = "Wentylatory";
var gameCpuNote$3 = "CPU zachowuje bieżące ustawienia: jej podkręcenie jest wiarygodne dopiero po teście obciążeniowym, którego nie da się uruchamiać przy każdym starcie gry.";
var gameNoProfile$3 = "Bez profilu: używa bieżących ustawień";
var gameNotRunning$3 = "Uruchom grę, aby przypisać jej własny profil GPU i wentylatorów.";
var gameProfileActive$3 = "AKTYWNY";
var gameProfileApplied$3 = "Zastosowano profil gry";
var gameProfileNotApplied$3 = "Nie zastosowano profilu gry";
var gameProfileRestored$3 = "Przywrócono poprzednie ustawienia";
var gameProfileSave$3 = "Zapisz dla tej gry";
var gamesEmpty$3 = "Nie zapisano jeszcze żadnych gier.";
var gddr6Unavailable$3 = "Nie wykryto · najpierw zastosuj łatkę SMU w trybie pulpitu.";
var governor$3 = "Governor";
var governorConflict$3 = "Zarówno Cyan, jak i Oberon są aktywne. Zatrzymaj jeden w trybie pulpitu.";
var governorMissing$3 = "Włącz opcję Cyan lub Oberon w trybie pulpitu.";
var governorService$3 = "Usługa regulatora";
var gpuAction$3 = "Odśwież stan GPU i zweryfikuj aktywny zarządca w trybie pulpitu.";
var gpuBusyCause$3 = "GPU nie znajduje się w stanie bezczynności wymaganym do tej zmiany Oberon.";
var gpuBusyGuidance$3 = "Poczekaj, aż GPU powróci do 1000 MHz, a następnie spróbuj ponownie.";
var gpuCause$3 = "Aktywny gubernator lub stan aktywnego sprzętu nie zweryfikował żądanej zmiany.";
var gpuDbusAction$3 = "W trybie stacjonarnym pozostaw aktywny jeden regulator i poczekaj, aż D-Bus wyświetli komunikat Połączono.";
var gpuDbusCause$3 = "Cyan jest zatrzymany, nadal się uruchamia, jest błędnie skonfigurowany lub powoduje konflikt z Oberon.";
var gpuDbusFailed$3 = "Elementy sterujące GPU nie są gotowe.";
var gpuLive$3 = "Na żywo GPU";
var gpuOperationFailed$3 = "Operacja GPU nie powiodła się.";
var gpuRangeAction$3 = "Odśwież i wybierz jeden z aktualnie wyświetlanych profili GPU lub bezpiecznych punktów.";
var gpuRangeCause$3 = "Żądany punkt znajduje się poza bezpieczną tabelą zgłoszoną przez aktywnego gubernatora.";
var gpuRangeFailed$3 = "Wybrany zakres GPU nie jest teraz obsługiwany.";
var gpuVoltage$3 = "Napięcie";
var helperAction$3 = "Zainstaluj ponownie Centrum sterowania BC250 z trybu pulpitu i napraw Szybki dostęp.";
var helperCause$3 = "Pomocnik jest nieobecny, ma nieprawidłowe uprawnienia roota lub może zostać zmodyfikowany przez innego użytkownika.";
var helperFailed$3 = "Brak chronionego programu pomocniczego BC250 lub jest on niebezpieczny.";
var hide$3 = "Ukryj szczegóły";
var highFrequencyCyanOnly$3 = "Dostępne tylko przy aktywnym governorze Cyan.";
var highFrequencyPoints$3 = "Punkty TOML powyżej 2000 MHz";
var highFrequencyPointsHint$3 = "Eksperymentalne. Stabilność nie jest gwarantowana i może spowodować awarię ekranu lub systemu. To tylko edytuje plik TOML; nie zmienia aktywnego zakresu GPU.";
var unlockFrequencies$3 = "Odblokuj częstotliwości";
var inputVoltage$3 = "Wejście";
var install$3 = "Zainstaluj usługę";
var installExactProfile$3 = "Zainstalowany zostanie tylko dokładnie ten profil, który został zastosowany i zweryfikowany podczas tego rozruchu.";
var keep$3 = "Utrzymuj cel";
var layoutGrid$3 = "Siatka";
var layoutList$3 = "Lista";
var likelyCause$3 = "Prawdopodobna przyczyna";
var liveRoutingUnchanged$3 = "Trasowanie na żywo nie ulegnie zmianie.";
var loadingCpu$3 = "Odczytywanie pomocnika CPU i danych telemetrycznych…";
var loadingGpu$3 = "Odczytywanie stanu GPU…";
var loadingTopology$3 = "Odczytywanie topologii WGP…";
var manualApplyWarning$3 = "Testowane obciążeniem jak na pulpicie: kroki co 100 MHz do wykrytej częstotliwości z tą skalą (ok. 1–2 min). Jeśli krok się nie powiedzie, przywracany jest wykryty profil. Obserwuj temperaturę przed instalacją usługi.";
var memory$3 = "PAMIĘĆ";
var memoryAndVideo$3 = "Pamięć i wideo";
var mode$3 = "Tryb";
var monitoring$3 = "Monitorowanie";
var more$3 = "Więcej częstotliwości";
var next$3 = "Następny krok";
var no$3 = "Nie";
var oberonBusy$3 = "Poczekaj, aż GPU powróci do 1000 MHz";
var oberonIdle$3 = "Tylko bezczynne zmiany";
var oberonReady$3 = "Gotowy na zmianę";
var operationInProgress$3 = "Trwa operacja; stan GPU/CU wróci po jej zakończeniu.";
var pending$3 = "w toku";
var perGameProfiles$3 = "Profile dla gier";
var persistent$3 = "Trwałe";
var personalization$3 = "Personalizacja";
var power$3 = "ZASILANIE";
var profileBalanced$3 = "Zrównoważony";
var profileBenchmark$3 = "Benchmark";
var profileGaming$3 = "Gry";
var profileRecovery$3 = "Odzyskiwanie";
var protocolAction$3 = "Napraw Szybki dostęp w trybie pulpitu, a następnie uruchom ponownie moduł ładujący Decky.";
var protocolCause$3 = "Zaktualizowano tylko część Centrum sterowania BC250 lub Decky pozostawił działający starszy proces wtyczek.";
var protocolFailed$3 = "Szybki dostęp i jego pomocnik to różne wersje.";
var ramTotal$3 = "RAM całkowity";
var ramUsed$3 = "Użyta RAM";
var readOnly$3 = "tylko czytać";
var refreshInterval$3 = "Częstotliwość odświeżania";
var refreshIntervalHint$3 = "Określa, jak często odświeżana jest karta Monitorowanie i czujniki GDDR6. Nie wpływa na szybkość zastosowania zmiany.";
var remove$3 = "Usuń usługę";
var removeGame$3 = "Usuń";
var restore$3 = "Przywróć stan aktywny";
var retryGuidance$3 = "Poczekaj kilka sekund i spróbuj ponownie.";
var runAutomaticFirst$3 = "Najpierw uruchom automatyczne skalowanie";
var safeCuMinimum$3 = "Szybki dostęp zapewnia bezpieczne minimum 24 CU.";
var safeRange$3 = "zatwierdzony zakres";
var save$3 = "Zapisz wybór";
var savedGames$3 = "Zapisane gry";
var sensorLayout$3 = "Układ czujników";
var serviceNotInstalled$3 = "Nie zainstalowano usługi regulatora. Przygotuj ją w trybie pulpitu.";
var serviceRemovedBootProfile$3 = "Usługa zostaje usunięta; wykryty profil pozostaje dostępny podczas tego rozruchu.";
var serviceRunningBoot$3 = "Działa · uruchamia się przy starcie";
var serviceRunningNoBoot$3 = "Działa · nie włączona przy starcie";
var serviceStopped$3 = "Zatrzymana · wyłączona przy starcie";
var serviceStoppedBoot$3 = "Zatrzymana · włączona przy starcie";
var settingsTab$3 = "Ustawienia";
var snapshotWarning$3 = "Nie można zaktualizować udostępnionej migawki CU. Odśwież przed wprowadzeniem kolejnej zmiany CU.";
var speed$3 = "Prędkość PWM";
var stale$3 = "Dane są nieaktualne";
var storage$3 = "PAMIĘĆ MASOWA";
var storageTotal$3 = "Całkowite";
var storageUsed$3 = "Użyte";
var stressMissing$3 = "Brak zależności naprężenia wymaganej przez program bc250-detect.";
var success$3 = "Zmiana zweryfikowana";
var swapTotal$3 = "Swap całkowity";
var swapUsed$3 = "Użyty swap";
var target$3 = "Cel CU";
var timeoutAction$3 = "Przed ponowną próbą sprawdź tryb pulpitu pod kątem działającego procesu lub błędu usługi.";
var timeoutCause$3 = "Pomocnik, usługa, odczyt zwrotny sprzętu lub zewnętrzny zestaw narzędzi przestały odpowiadać.";
var timeoutFailed$3 = "Operacja przekroczyła limit czasu bezpieczeństwa.";
var topologyUnavailable$3 = "Topologia WGP jest niedostępna.";
var totalPower$3 = "Moc całkowita";
var ttmLimit$3 = "Limit TTM";
var unavailable$3 = "niedostępne";
var unchanged$3 = "Bez zmian";
var unknownCause$3 = "Szybki dostęp otrzymał błąd, który nie pasuje jeszcze do znanego komponentu.";
var usage$3 = "Obciążenie";
var voltageApplyPoints$3 = "Zastosuj punkty";
var voltageConfirm$3 = "Governor Cyan uruchomi się ponownie, aby odczytać nową krzywą, a potem przywróci bieżący zakres częstotliwości. Sprawdź stabilność, zanim na niej polegniesz.";
var voltageCustom$3 = "Własna";
var voltageDiscard$3 = "Odrzuć";
var voltageGovernor$3 = "Governor";
var voltageHint$3 = "Dodaje napięcie tylko punktom od 2000 MHz. Poniżej zmienisz jeden punkt krokiem 5 mV; wartość governora jest minimum.";
var voltageLab$3 = "Laboratorium napięcia";
var voltageNeedsCyan$3 = "Uruchom governor Cyan, aby zmienić krzywą napięcia.";
var vramApply$3 = "Zastosuj VRAM";
var vramApplyDescription$3 = "Zapisuje przydział VRAM bezpośrednio do CMOS. Taktowanie i czasy pamięci pozostają bez zmian.";
var vramCurrentSize$3 = "Bieżący rozmiar";
var vramPartition$3 = "PODZIAŁ VRAM";
var vramPending$3 = "Zmiana oczekująca";
var vramRebootRequired$3 = "Zaczyna działać po następnym restarcie.";
var vramUnavailable$3 = "Podział VRAM jest niedostępny w tym systemie.";
var vrmUnavailable$3 = "Nie wykryto · sprawdź instrukcję czujnika zasilania.";
var yes$3 = "Tak";
var serviceStarting$3 = "Uruchamianie lub błąd uruchamiania · ponawianie";
var governorStopped$3 = "Usługa governora nie działa. Użyj poniżej „Włącz usługę”.";
var governorUnresponsive$3 = "Cyan nie odpowiada (odczyt użycia \"process\" blokuje go przy uruchomionej grze). Sterowanie zakresem nie zadziała, dopóki nie odpowie; zmień odczyt użycia na busy-flag.";
var compatStaged$3 = "Cyan nie działa: zmiana zostanie zapisana, a Cyan uruchomi się z nią ponownie (jeśli jest włączony) lub użyje jej przy następnym starcie.";
var cpuPresetBoardAverage$3 = "Przeciętna płyta";
var cpuPresetMidPoint$3 = "Punkt środkowy";
var cpuPresetSafeMaximum$3 = "Bezpieczne maksimum";
var cuKernelManaged$3 = "Jądro BC-250 zarządza jednostkami obliczeniowymi (bc250_cc_write_mode=3) i odblokowało je wszystkie przy starcie. Ta karta jest tylko do odczytu; wyłącz odblokowanie CU przez jądro w trybie pulpitu, aby zmienić routing.";
var cpuMonitorApplying$3 = "Chwileczkę: podkręcanie CPU do {target} MHz jest stosowane i testowane obciążeniem. Obserwuj temperatury w trakcie.";
var cpuCoreLabel$3 = "Rdzeń";
var cpuCoreLocked$3 = "Zablokowany";
var cpuCoresSummary$3 = "{active}/{total} rdzeni · {threads} wątków";
var cpuNow$3 = "Bieżące taktowanie";
var cpuTemperature$3 = "Temperatura";
var cpuOcTitle$3 = "Podkręcanie";
var cpuEstimatedVid$3 = "Szacowany VID";
var cpuOnBoot$3 = "Stosowane przy starcie";
var cpuModeBoot$3 = "Usługa startowa";
var cpuThermalLimit$3 = "Limit temperatury";
var gpuDetails$3 = "Szczegóły";
var gpuActiveRange$3 = "Aktywny zakres";
var gpuValidatedRange$3 = "Zweryfikowany zakres";
var gpuMemoryClock$3 = "Zegar pamięci";
var gpuSocClock$3 = "Zegar SoC";
var gpuFabricClock$3 = "Zegar fabric";
var gddr6Monitoring$3 = "Monitorowanie GDDR6";
var gddr6MonitoringHint$3 = "Odczytuje przez SMU temperaturę każdego układu pamięci, dopóki jest włączone, maksymalnie 10 minut; potem wyłącza się samo, jak w aplikacji na pulpit. SMU dzielą governor GPU i podkręcanie CPU.";
var gddr6Off$3 = "Monitorowanie wyłączone";
var gddr6LiveButton$3 = "Monitoruj na żywo";
var gddr6LiveLeft$3 = "Na żywo · zostało {minutes} min";
var gddr6PatchButton$3 = "Zastosuj łatkę GDDR6 (ten rozruch)";
var gddr6PatchTitle$3 = "Zastosować łatkę temperatury GDDR6?";
var gddr6PatchConfirm$3 = "Zapisuje w SMU sprawdzoną łatkę bc250-memory-temperature, aby do następnego restartu można było odczytywać temperatury pamięci. Powstała przez inżynierię wsteczną i według autora nie jest w pełni zweryfikowana: błędny stan może zakłócić ruch GDDR6 i spowodować niestabilność lub zawieszenie. Tylko dla firmware P3.0; czeka, jeśli governor GPU się uruchamia.";
var gddr6PatchOk$3 = "Zastosuj łatkę";
var gddr6PatchInactive$3 = "Łatka GDDR6 nie jest zastosowana w tym rozruchu.";
var gddr6Patching$3 = "Stosowanie łatki GDDR6…";
var memoryMonitoring$3 = "Monitorowanie pamięci";
var ttmTitle$3 = "LIMIT PAMIĘCI GPU";
var ttmHelp$3 = "Ile pamięci systemowej GPU może użyć ponad swoją VRAM (GTT). Gry, którym brakuje VRAM, korzystają z niej.";
var ttmNow$3 = "GTT teraz";
var ttmNextBoot$3 = "Następny rozruch";
var ttmKernelDefault$3 = "Domyślne jądra";
var ttmSetElsewhereShort$3 = "ustawione gdzie indziej";
var ttmSetElsewhere$3 = "Ten limit ustawiono poza Control Center i pozostaje bez zmian.";
var ttmReading$3 = "Odczyt limitu pamięci GPU…";
var ttmUnavailable$3 = "W tym systemie nie można ustawić limitu pamięci GPU.";
var ttmApply$3 = "Zastosuj limit";
var ttmApplyDescription$3 = "Zapisywany jako argument rozruchu jądra, ten sam, którego używa aplikacja na pulpit. W Bazzite rpm-ostree tworzy nowe wdrożenie, co może potrwać minutę.";
var ttmGttOverride$3 = "Ustawiono amdgpu.gttsize={value}, który zastępuje ten limit; najpierw go usuń.";
var ttmLegacy$3 = "Starsza wersja Control Center ustawia limit przy każdym rozruchu; zastosuj lub przywróć raz, aby przenieść go do argumentu rozruchu.";
var ttmVramPending$3 = "Czeka nowy rozmiar VRAM: po następnym rozruchu będzie {size} pamięci systemowej, więc większe limity nie są oferowane.";
var vramTtmConflict$3 = "Limit pamięci GPU ustawiony na następny rozruch ({limit}) jest większy niż {size} pamięci systemowej, które zostawia ten rozmiar VRAM. Potem obniż limit.";
var ttmFailed$3 = "Nie udało się zmienić limitu pamięci GPU.";
var ttmCause$3 = "Ten system nie może zachować argumentu rozruchu, inne narzędzie już ustawiło limit albo program rozruchowy lub rpm-ostree odrzucił zmianę.";
var ttmAction$3 = "Przeczytaj przyczynę w sekcji Limit pamięci GPU i spróbuj ponownie, gdy program rozruchowy lub rpm-ostree będzie wolny.";
var gpuResets$3 = "Resety GPU";
var gpuResetsNone$3 = "Brak od uruchomienia";
var gpuResetsHint$3 = "Dziennik jądra pokazuje, że GPU zawieszał się od startu systemu. Szczegóły są w GPU › Szczegóły.";
var privilegeFailed$3 = "Szybki dostęp nie działa z uprawnieniami roota.";
var privilegeAction$3 = "Uruchom ponownie Decky Loader; jeśli to się powtórzy, zainstaluj ponownie Szybki dostęp z trybu pulpitu.";
var contextFailed$3 = "Ten system nie może uruchomić Szybkiego dostępu.";
var contextAction$3 = "Na tym systemie używaj Centrum sterowania BC250 w trybie pulpitu.";
var hardwareFailed$3 = "Nie wykryto sprzętu BC-250.";
var hardwareAction$3 = "Uruchom ponownie z jądrem BC250 i sprawdź, czy GPU (1002:13fe) jest na liście.";
var requestFailed$3 = "Panel poprosił o wartość, która nie jest oferowana.";
var requestAction$3 = "Zamknij i otwórz ponownie Szybki dostęp, a potem wybierz jedną z pokazanych wartości.";
var internalFailed$3 = "Pomocnik zatrzymał się nieoczekiwanie.";
var internalAction$3 = "Spróbuj jeszcze raz; jeśli to się powtórzy, skopiuj szczegóły dla wsparcia.";
var backendFailed$3 = "Backend wtyczki napotkał nieoczekiwany błąd.";
var noResponseFailed$3 = "Backend wtyczki nie odpowiedział.";
var noResponseAction$3 = "Zamknij i otwórz ponownie Szybki dostęp; jeśli to się powtórzy, uruchom ponownie Decky Loader.";
var gpuServiceFailed$3 = "Usługa governora GPU nie zmieniła się.";
var gpuServiceAction$3 = "W trybie pulpitu zostaw włączony tylko jeden governor i sprawdź stan jego usługi.";
var gpuConflictFailed$3 = "Cyan i Oberon są aktywne jednocześnie.";
var gpuVerifyFailed$3 = "GPU nie potwierdziło zmiany.";
var gpuVoltageFailed$3 = "Krzywa napięcia GPU nie została zmieniona.";
var gpuBusyFailed$3 = "GPU nie jest bezczynne.";
var cuKernelFailed$3 = "Jądro zarządza jednostkami Compute Units.";
var cuKernelAction$3 = "Wyłącz odblokowanie CU w jądrze w trybie pulpitu, aby zmienić tu routing.";
var fanExternalFailed$3 = "Wentylator jest przekazany innemu programowi.";
var fanExternalAction$3 = "Najpierw odzyskaj kontrolę na stronie Wentylatory w trybie pulpitu.";
var cpuServiceFailed$3 = "Usługa rozruchowa CPU nie zmieniła się.";
var cpuServiceAction$3 = "Zainstaluj ją dopiero, gdy dokładny profil przejdzie test na żywo w tym uruchomieniu.";
var vramFailed$3 = "Nie udało się zmienić rozmiaru VRAM.";
var vramAction$3 = "Wybierz jeden z oferowanych rozmiarów; jeśli to się powtórzy, zastosuj go z trybu pulpitu.";
var gddr6Failed$3 = "Łatka temperatury GDDR6 nie została zastosowana.";
var gddr6Action$3 = "Wymaga firmware P3.0 i governora GPU, który zakończył uruchamianie.";
var gameProfilesFailed$3 = "Profil dla gry nie został zapisany.";
var gameProfilesAction$3 = "Usuń grę, w którą już nie grasz, i zapisz ponownie.";
var desktopCode$3 = "Kod pulpitu";
var exitStatus$3 = "Kod wyjścia";
var copyDetails$3 = "Kopiuj szczegóły";
var copied$3 = "Skopiowano szczegóły";
var copyFailed$3 = "Kopiowanie nie jest tu dostępne";
var pythonAction$3 = "Pomocnik wymaga Pythona 3.11 lub nowszego; zaktualizuj system i zainstaluj ponownie z trybu pulpitu.";
var fanModeFirmware$3 = "BIOS";
var fanModeFixed$3 = "Stała";
var fanModeCurve$3 = "Krzywa";
var fanModeMix$3 = "Mieszanka";
var fanPump$3 = "Pompa";
var fanStopped$3 = "Wentylator zatrzymany";
var fanServiceDrives$3 = "Tym złączem steruje usługa wentylatorów pulpitu. Prędkość ustawiona tutaj wstrzymuje ją, dopóki jej nie wznowisz.";
var fanPumpFloor$3 = "To złącze zasila pompę: nigdy nie pracuje poniżej 30 %.";
var fanResume$3 = "Wznów usługę wentylatorów";
var sleepTab$3 = "Uśpienie";
var sleepTitle$3 = "NATYWNE UŚPIENIE";
var sleepStatus$3 = "GOTOWOŚĆ PO URUCHOMIENIU";
var sleepMode$3 = "TRYB PRZYCISKU UŚPIENIA";
var sleepPowerOff$3 = "ZACHOWANIE PRZY WYŁĄCZANIU";
var sleepHibernateDisk$3 = "WYŁĄCZANIE PO HIBERNACJI S4";
var sleepActions$3 = "SZYBKIE DZIAŁANIA";
var sleepNotInstalled$3 = "Pakiet bc250-native-sleep nie jest zainstalowany";
var sleepInstallHint$3 = "Zainstaluj go w BC250 Control Center → Ustawienia dodatkowe → Zgodność → System.";
var sleepLoading$3 = "Sprawdzanie bc250-native-sleep…";
var sleepModeS3$3 = "S3";
var sleepModeS4$3 = "S4";
var sleepModePause$3 = "Pauza";
var sleepDescS3$3 = "ACPI S3 (~10 W): uśpienie w mniej niż 1 s, wybudzenie w około 6–15 s. Gra i sesja pozostają aktywne.";
var sleepDescS4$3 = "Hibernacja S4 (~5,5 W): zapisuje zawartość RAM na dysku i wyłącza komputer. Zachowuje wszystkie odblokowane rdzenie.";
var sleepDescPause$3 = "Szybka pauza: wstrzymuje grę (SIGSTOP), wycisza dźwięk, usypia telewizor i spowalnia wentylatory (ochrona przy 65 °C). Natychmiastowe wznowienie z zachowaniem wszystkich rdzeni.";
var sleepUnlockedWarn$3 = "Po odblokowaniu 8 rdzeni wybudzenie z S3 pozostawia tylko 6 do następnego restartu. S4 lub szybka pauza zachowują wszystkie 8.";
var sleepShutdownDefault$3 = "Normalne";
var sleepShutdownWake$3 = "Wybudzanie przez USB";
var sleepShutdownDefaultDesc$3 = "Standardowe wyłączenie S5 z wyłączonym wybudzaniem przez GPE, aby zapobiec samoczynnemu włączaniu.";
var sleepShutdownWakeDesc$3 = "Korzysta z S4 z zram (~5 W). Przewodowy pad lub odbiornik 2,4 GHz w niebieskim porcie USB 3.0 może włączyć płytę.";
var sleepDiskPlatform$3 = "Platforma";
var sleepDiskShutdown$3 = "Wyłączenie";
var sleepDiskDesc$3 = "Wybierz „Wyłączenie”, jeśli po hibernacji w trybie „Platforma” (ACPI) wentylatory lub diody nadal działają.";
var sleepNow$3 = "Uśpij teraz";
var sleepHibernateNow$3 = "Hibernuj (S4)";
var sleepPauseNow$3 = "Szybka pauza";
var sleepResumeNow$3 = "Wznów po pauzie";
var sleepReady$3 = "Gotowe";
var sleepOff$3 = "Wyłączone";
var sleepThreads$3 = "Wątki CPU";
var sleepModule$3 = "Moduł bc250_pm";
var pl = {
	sleepDiskStorage: sleepDiskStorage$3,
	sleepEightCores: sleepEightCores$3,
	sleepInstant: sleepInstant$3,
	sleepHibernateStatus: sleepHibernateStatus$3,
	waitingForSample: waitingForSample$3,
	accentBlue: accentBlue$3,
	accentColor: accentColor$3,
	accentCyan: accentCyan$3,
	accentGreen: accentGreen$3,
	accentOrange: accentOrange$3,
	accentPurple: accentPurple$3,
	accentWhite: accentWhite$3,
	aceHint: aceHint$3,
	aceInUse: aceInUse$3,
	aceMeasuring: aceMeasuring$3,
	advanced: advanced$3,
	allSensors: allSensors$3,
	apply: apply$3,
	applyAutomatically: applyAutomatically$3,
	applyChanges: applyChanges$3,
	assignProfile: assignProfile$3,
	automatic: automatic$3,
	automaticApplyWarning: automaticApplyWarning$3,
	board: board$3,
	boardSetup: boardSetup$3,
	busyAction: busyAction$3,
	busyCause: busyCause$3,
	busyFailed: busyFailed$3,
	cancel: cancel$3,
	channel: channel$3,
	close: close$3,
	compatApply: compatApply$3,
	compatConfirm: compatConfirm$3,
	compatFixFrequency: compatFixFrequency$3,
	compatFixMetrics: compatFixMetrics$3,
	compatHint: compatHint$3,
	compatNeedsCyan: compatNeedsCyan$3,
	compatProcessWarning: compatProcessWarning$3,
	compatSetMethod: compatSetMethod$3,
	compatTitle: compatTitle$3,
	compatTemperature: compatTemperature$3,
	compatUsage: compatUsage$3,
	compute: compute$3,
	controller: controller$3,
	cpuApplyAuto: cpuApplyAuto$3,
	cpuApplyManual: cpuApplyManual$3,
	cpuApplying: cpuApplying$3,
	cpuCause: cpuCause$3,
	cpuDetectHelp: cpuDetectHelp$3,
	cpuDetected: cpuDetected$3,
	cpuFrequency: cpuFrequency$3,
	cpuGuidance: cpuGuidance$3,
	cpuHelperUnavailable: cpuHelperUnavailable$3,
	cpuLiveClock: cpuLiveClock$3,
	cpuManual: cpuManual$3,
	cpuManualHelp: cpuManualHelp$3,
	cpuNeedsDetection: cpuNeedsDetection$3,
	cpuOperationFailed: cpuOperationFailed$3,
	cpuPleaseWait: cpuPleaseWait$3,
	cpuScale: cpuScale$3,
	cpuStatusUnavailable: cpuStatusUnavailable$3,
	cpuTarget: cpuTarget$3,
	cpuTrial: cpuTrial$3,
	cpuVerifyAction: cpuVerifyAction$3,
	cpuVerifyCause: cpuVerifyCause$3,
	cpuVerifyFailed: cpuVerifyFailed$3,
	cpuVidCeiling: cpuVidCeiling$3,
	cpuVoltage: cpuVoltage$3,
	cuBackendAction: cuBackendAction$3,
	cuBackendCause: cuBackendCause$3,
	cuBackendFailed: cuBackendFailed$3,
	cuCause: cuCause$3,
	cuGuidance: cuGuidance$3,
	cuOperationFailed: cuOperationFailed$3,
	current: current$3,
	details: details$3,
	detected: detected$3,
	diagnosticCode: diagnosticCode$3,
	disableHighPoints: disableHighPoints$3,
	disableService: disableService$3,
	disableServiceHint: disableServiceHint$3,
	disabled: disabled$3,
	editProfile: editProfile$3,
	elapsed: elapsed$3,
	enableHighPoints: enableHighPoints$3,
	enableService: enableService$3,
	enableServiceHint: enableServiceHint$3,
	enabled: enabled$3,
	error: error$3,
	estimated: estimated$3,
	external: external$3,
	fan: fan$3,
	fanBalanced: fanBalanced$3,
	fanBoost: fanBoost$3,
	fanCause: fanCause$3,
	fanGuidance: fanGuidance$3,
	fanOperationFailed: fanOperationFailed$3,
	fanPresets: fanPresets$3,
	fanPresetsHint: fanPresetsHint$3,
	fanQuiet: fanQuiet$3,
	fanRpmObserved: fanRpmObserved$3,
	fanUnverified: fanUnverified$3,
	fanWiring: fanWiring$3,
	fans: fans$3,
	gameCpuNote: gameCpuNote$3,
	gameNoProfile: gameNoProfile$3,
	gameNotRunning: gameNotRunning$3,
	gameProfileActive: gameProfileActive$3,
	gameProfileApplied: gameProfileApplied$3,
	gameProfileNotApplied: gameProfileNotApplied$3,
	gameProfileRestored: gameProfileRestored$3,
	gameProfileSave: gameProfileSave$3,
	gamesEmpty: gamesEmpty$3,
	gddr6Unavailable: gddr6Unavailable$3,
	governor: governor$3,
	governorConflict: governorConflict$3,
	governorMissing: governorMissing$3,
	governorService: governorService$3,
	gpuAction: gpuAction$3,
	gpuBusyCause: gpuBusyCause$3,
	gpuBusyGuidance: gpuBusyGuidance$3,
	gpuCause: gpuCause$3,
	gpuDbusAction: gpuDbusAction$3,
	gpuDbusCause: gpuDbusCause$3,
	gpuDbusFailed: gpuDbusFailed$3,
	gpuLive: gpuLive$3,
	gpuOperationFailed: gpuOperationFailed$3,
	gpuRangeAction: gpuRangeAction$3,
	gpuRangeCause: gpuRangeCause$3,
	gpuRangeFailed: gpuRangeFailed$3,
	gpuVoltage: gpuVoltage$3,
	helperAction: helperAction$3,
	helperCause: helperCause$3,
	helperFailed: helperFailed$3,
	hide: hide$3,
	highFrequencyCyanOnly: highFrequencyCyanOnly$3,
	highFrequencyPoints: highFrequencyPoints$3,
	highFrequencyPointsHint: highFrequencyPointsHint$3,
	unlockFrequencies: unlockFrequencies$3,
	inputVoltage: inputVoltage$3,
	install: install$3,
	installExactProfile: installExactProfile$3,
	keep: keep$3,
	layoutGrid: layoutGrid$3,
	layoutList: layoutList$3,
	likelyCause: likelyCause$3,
	liveRoutingUnchanged: liveRoutingUnchanged$3,
	loadingCpu: loadingCpu$3,
	loadingGpu: loadingGpu$3,
	loadingTopology: loadingTopology$3,
	manualApplyWarning: manualApplyWarning$3,
	memory: memory$3,
	memoryAndVideo: memoryAndVideo$3,
	mode: mode$3,
	monitoring: monitoring$3,
	more: more$3,
	next: next$3,
	no: no$3,
	oberonBusy: oberonBusy$3,
	oberonIdle: oberonIdle$3,
	oberonReady: oberonReady$3,
	operationInProgress: operationInProgress$3,
	pending: pending$3,
	perGameProfiles: perGameProfiles$3,
	persistent: persistent$3,
	personalization: personalization$3,
	power: power$3,
	profileBalanced: profileBalanced$3,
	profileBenchmark: profileBenchmark$3,
	profileGaming: profileGaming$3,
	profileRecovery: profileRecovery$3,
	protocolAction: protocolAction$3,
	protocolCause: protocolCause$3,
	protocolFailed: protocolFailed$3,
	ramTotal: ramTotal$3,
	ramUsed: ramUsed$3,
	readOnly: readOnly$3,
	refreshInterval: refreshInterval$3,
	refreshIntervalHint: refreshIntervalHint$3,
	remove: remove$3,
	removeGame: removeGame$3,
	restore: restore$3,
	retryGuidance: retryGuidance$3,
	runAutomaticFirst: runAutomaticFirst$3,
	safeCuMinimum: safeCuMinimum$3,
	safeRange: safeRange$3,
	save: save$3,
	savedGames: savedGames$3,
	sensorLayout: sensorLayout$3,
	serviceNotInstalled: serviceNotInstalled$3,
	serviceRemovedBootProfile: serviceRemovedBootProfile$3,
	serviceRunningBoot: serviceRunningBoot$3,
	serviceRunningNoBoot: serviceRunningNoBoot$3,
	serviceStopped: serviceStopped$3,
	serviceStoppedBoot: serviceStoppedBoot$3,
	settingsTab: settingsTab$3,
	snapshotWarning: snapshotWarning$3,
	speed: speed$3,
	stale: stale$3,
	storage: storage$3,
	storageTotal: storageTotal$3,
	storageUsed: storageUsed$3,
	stressMissing: stressMissing$3,
	success: success$3,
	swapTotal: swapTotal$3,
	swapUsed: swapUsed$3,
	target: target$3,
	timeoutAction: timeoutAction$3,
	timeoutCause: timeoutCause$3,
	timeoutFailed: timeoutFailed$3,
	topologyUnavailable: topologyUnavailable$3,
	totalPower: totalPower$3,
	ttmLimit: ttmLimit$3,
	unavailable: unavailable$3,
	unchanged: unchanged$3,
	unknownCause: unknownCause$3,
	usage: usage$3,
	voltageApplyPoints: voltageApplyPoints$3,
	voltageConfirm: voltageConfirm$3,
	voltageCustom: voltageCustom$3,
	voltageDiscard: voltageDiscard$3,
	voltageGovernor: voltageGovernor$3,
	voltageHint: voltageHint$3,
	voltageLab: voltageLab$3,
	voltageNeedsCyan: voltageNeedsCyan$3,
	vramApply: vramApply$3,
	vramApplyDescription: vramApplyDescription$3,
	vramCurrentSize: vramCurrentSize$3,
	vramPartition: vramPartition$3,
	vramPending: vramPending$3,
	vramRebootRequired: vramRebootRequired$3,
	vramUnavailable: vramUnavailable$3,
	vrmUnavailable: vrmUnavailable$3,
	yes: yes$3,
	serviceStarting: serviceStarting$3,
	governorStopped: governorStopped$3,
	governorUnresponsive: governorUnresponsive$3,
	compatStaged: compatStaged$3,
	cpuPresetBoardAverage: cpuPresetBoardAverage$3,
	cpuPresetMidPoint: cpuPresetMidPoint$3,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$3,
	cuKernelManaged: cuKernelManaged$3,
	cpuMonitorApplying: cpuMonitorApplying$3,
	cpuCoreLabel: cpuCoreLabel$3,
	cpuCoreLocked: cpuCoreLocked$3,
	cpuCoresSummary: cpuCoresSummary$3,
	cpuNow: cpuNow$3,
	cpuTemperature: cpuTemperature$3,
	cpuOcTitle: cpuOcTitle$3,
	cpuEstimatedVid: cpuEstimatedVid$3,
	cpuOnBoot: cpuOnBoot$3,
	cpuModeBoot: cpuModeBoot$3,
	cpuThermalLimit: cpuThermalLimit$3,
	gpuDetails: gpuDetails$3,
	gpuActiveRange: gpuActiveRange$3,
	gpuValidatedRange: gpuValidatedRange$3,
	gpuMemoryClock: gpuMemoryClock$3,
	gpuSocClock: gpuSocClock$3,
	gpuFabricClock: gpuFabricClock$3,
	gddr6Monitoring: gddr6Monitoring$3,
	gddr6MonitoringHint: gddr6MonitoringHint$3,
	gddr6Off: gddr6Off$3,
	gddr6LiveButton: gddr6LiveButton$3,
	gddr6LiveLeft: gddr6LiveLeft$3,
	gddr6PatchButton: gddr6PatchButton$3,
	gddr6PatchTitle: gddr6PatchTitle$3,
	gddr6PatchConfirm: gddr6PatchConfirm$3,
	gddr6PatchOk: gddr6PatchOk$3,
	gddr6PatchInactive: gddr6PatchInactive$3,
	gddr6Patching: gddr6Patching$3,
	memoryMonitoring: memoryMonitoring$3,
	ttmTitle: ttmTitle$3,
	ttmHelp: ttmHelp$3,
	ttmNow: ttmNow$3,
	ttmNextBoot: ttmNextBoot$3,
	ttmKernelDefault: ttmKernelDefault$3,
	ttmSetElsewhereShort: ttmSetElsewhereShort$3,
	ttmSetElsewhere: ttmSetElsewhere$3,
	ttmReading: ttmReading$3,
	ttmUnavailable: ttmUnavailable$3,
	ttmApply: ttmApply$3,
	ttmApplyDescription: ttmApplyDescription$3,
	ttmGttOverride: ttmGttOverride$3,
	ttmLegacy: ttmLegacy$3,
	ttmVramPending: ttmVramPending$3,
	vramTtmConflict: vramTtmConflict$3,
	ttmFailed: ttmFailed$3,
	ttmCause: ttmCause$3,
	ttmAction: ttmAction$3,
	gpuResets: gpuResets$3,
	gpuResetsNone: gpuResetsNone$3,
	gpuResetsHint: gpuResetsHint$3,
	privilegeFailed: privilegeFailed$3,
	privilegeAction: privilegeAction$3,
	contextFailed: contextFailed$3,
	contextAction: contextAction$3,
	hardwareFailed: hardwareFailed$3,
	hardwareAction: hardwareAction$3,
	requestFailed: requestFailed$3,
	requestAction: requestAction$3,
	internalFailed: internalFailed$3,
	internalAction: internalAction$3,
	backendFailed: backendFailed$3,
	noResponseFailed: noResponseFailed$3,
	noResponseAction: noResponseAction$3,
	gpuServiceFailed: gpuServiceFailed$3,
	gpuServiceAction: gpuServiceAction$3,
	gpuConflictFailed: gpuConflictFailed$3,
	gpuVerifyFailed: gpuVerifyFailed$3,
	gpuVoltageFailed: gpuVoltageFailed$3,
	gpuBusyFailed: gpuBusyFailed$3,
	cuKernelFailed: cuKernelFailed$3,
	cuKernelAction: cuKernelAction$3,
	fanExternalFailed: fanExternalFailed$3,
	fanExternalAction: fanExternalAction$3,
	cpuServiceFailed: cpuServiceFailed$3,
	cpuServiceAction: cpuServiceAction$3,
	vramFailed: vramFailed$3,
	vramAction: vramAction$3,
	gddr6Failed: gddr6Failed$3,
	gddr6Action: gddr6Action$3,
	gameProfilesFailed: gameProfilesFailed$3,
	gameProfilesAction: gameProfilesAction$3,
	desktopCode: desktopCode$3,
	exitStatus: exitStatus$3,
	copyDetails: copyDetails$3,
	copied: copied$3,
	copyFailed: copyFailed$3,
	pythonAction: pythonAction$3,
	fanModeFirmware: fanModeFirmware$3,
	fanModeFixed: fanModeFixed$3,
	fanModeCurve: fanModeCurve$3,
	fanModeMix: fanModeMix$3,
	fanPump: fanPump$3,
	fanStopped: fanStopped$3,
	fanServiceDrives: fanServiceDrives$3,
	fanPumpFloor: fanPumpFloor$3,
	fanResume: fanResume$3,
	sleepTab: sleepTab$3,
	sleepTitle: sleepTitle$3,
	sleepStatus: sleepStatus$3,
	sleepMode: sleepMode$3,
	sleepPowerOff: sleepPowerOff$3,
	sleepHibernateDisk: sleepHibernateDisk$3,
	sleepActions: sleepActions$3,
	sleepNotInstalled: sleepNotInstalled$3,
	sleepInstallHint: sleepInstallHint$3,
	sleepLoading: sleepLoading$3,
	sleepModeS3: sleepModeS3$3,
	sleepModeS4: sleepModeS4$3,
	sleepModePause: sleepModePause$3,
	sleepDescS3: sleepDescS3$3,
	sleepDescS4: sleepDescS4$3,
	sleepDescPause: sleepDescPause$3,
	sleepUnlockedWarn: sleepUnlockedWarn$3,
	sleepShutdownDefault: sleepShutdownDefault$3,
	sleepShutdownWake: sleepShutdownWake$3,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$3,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$3,
	sleepDiskPlatform: sleepDiskPlatform$3,
	sleepDiskShutdown: sleepDiskShutdown$3,
	sleepDiskDesc: sleepDiskDesc$3,
	sleepNow: sleepNow$3,
	sleepHibernateNow: sleepHibernateNow$3,
	sleepPauseNow: sleepPauseNow$3,
	sleepResumeNow: sleepResumeNow$3,
	sleepReady: sleepReady$3,
	sleepOff: sleepOff$3,
	sleepThreads: sleepThreads$3,
	sleepModule: sleepModule$3
};

var sleepDiskStorage$2 = "Em disco";
var sleepEightCores$2 = "8 núcleos";
var sleepInstant$2 = "Imediata";
var sleepHibernateStatus$2 = "Hibernação S4";
var waitingForSample$2 = "Aguardando leitura";
var accentBlue$2 = "Azul";
var accentColor$2 = "Cor de destaque";
var accentCyan$2 = "Ciano";
var accentGreen$2 = "Verde";
var accentOrange$2 = "Laranja";
var accentPurple$2 = "Roxo";
var accentWhite$2 = "Branco";
var aceHint$2 = "Tempo nas filas de computação, lido do amdgpu com qualquer driver: o Mesa do MastaG (async compute ativo por padrão) ou o GFX1013 da app. Só sobe quando um jogo usa mesmo o async compute.";
var aceInUse$2 = "Async compute (ACE) em uso";
var aceMeasuring$2 = "Medindo…";
var advanced$2 = "Avançado";
var allSensors$2 = "Todos";
var apply$2 = "Aplicar";
var applyAutomatically$2 = "Aplicar ao abrir um jogo";
var applyChanges$2 = "Aplicar alterações";
var assignProfile$2 = "Atribuir perfil";
var automatic$2 = "Automático";
var automaticApplyWarning$2 = "bc250-detect testará a CPU sob carga, derivará a escala e aplicará apenas o resultado encontrado. Monitore temperaturas e estabilidade.";
var board$2 = "Placa";
var boardSetup$2 = "Configuração da placa";
var busyAction$2 = "Aguarde a conclusão da operação atual, atualize e tente novamente uma vez.";
var busyCause$2 = "Uma impressão anterior, fluxo de trabalho de desktop ou kit de ferramentas externo ainda mantém o bloqueio de hardware.";
var busyFailed$2 = "Outra operação BC250 ainda está em execução.";
var cancel$2 = "Cancelar";
var channel$2 = "Canal PWM";
var close$2 = "Dispensar";
var compatApply$2 = "Aplicar compatibilidade";
var compatConfirm$2 = "O Cyan reinicia para aplicar isto. Se ele estava respondendo, a sua faixa de frequência atual é restaurada.";
var compatFixFrequency$2 = "Corrigir frequências";
var compatFixMetrics$2 = "Corrigir métricas";
var compatHint$2 = "Só toque nisto se as leituras acima parecerem erradas.";
var compatNeedsCyan$2 = "Instale o Cyan (ou pare o Oberon) no Modo Desktop para alterar isto.";
var compatProcessWarning$2 = "A leitura process percorre cada ficheiro aberto de cada programa. Com um jogo aberto, o Cyan deixa de responder: a gama, os pontos +2000 MHz e o laboratório de tensão deixam de funcionar até o jogo fechar. busy-flag é a predefinição.";
var compatSetMethod$2 = "Método do governor";
var compatTitle$2 = "Compatibilidade";
var compatTemperature$2 = "Leitura de temperatura";
var compatUsage$2 = "Leitura de uso";
var compute$2 = "UNIDADES DE COMPUTAÇÃO";
var controller$2 = "Controlador";
var cpuApplyAuto$2 = "Aplicar OC · escala automática";
var cpuApplyManual$2 = "Aplicar OC · escala manual";
var cpuApplying$2 = "Aplicando overclock de CPU";
var cpuCause$2 = "O detector, a dependência de estresse, o auxiliar SMU ou o perfil selecionado não foram concluídos com segurança.";
var cpuDetectHelp$2 = "Calibra sob carga e aplica o resultado exato";
var cpuDetected$2 = "Configuração detectada";
var cpuFrequency$2 = "Frequência-alvo";
var cpuGuidance$2 = "Revise o perfil validado no modo Desktop.";
var cpuHelperUnavailable$2 = "O auxiliar CPU protegido não está disponível.";
var cpuLiveClock$2 = "Frequência ao vivo";
var cpuManual$2 = "Escala manual";
var cpuManualHelp$2 = "Requer detecção automática nesta frequência";
var cpuNeedsDetection$2 = "Execute a detecção temporária antes de aplicar ou salvar um perfil.";
var cpuOperationFailed$2 = "A operação CPU falhou.";
var cpuPleaseWait$2 = "Aguarde · o teste está em execução";
var cpuScale$2 = "Escala SMU";
var cpuStatusUnavailable$2 = "O estado protegido da CPU não pôde ser lido.";
var cpuTarget$2 = "Alvo";
var cpuTrial$2 = "Detector SMU · limite térmico";
var cpuVerifyAction$2 = "Execute a detecção automática para esta frequência exata na inicialização atual antes de salvá-la.";
var cpuVerifyCause$2 = "A evidência do detector de mesma inicialização está faltando ou não corresponde à frequência e escala solicitadas.";
var cpuVerifyFailed$2 = "O resultado da CPU não pôde ser verificado.";
var cpuVidCeiling$2 = "1325 mV é o teto absoluto, não um alvo recomendado. Upstream recomenda ficar abaixo de 1300 mV.";
var cpuVoltage$2 = "VID máximo";
var cuBackendAction$2 = "Prepare o UMR no modo Desktop e, em seguida, sincronize o mapa CU ao vivo novamente.";
var cuBackendCause$2 = "UMR, seu banco de dados GPU ou o gerenciador ativo não corresponde à pilha em execução.";
var cuBackendFailed$2 = "O back-end do Compute Units não está pronto.";
var cuCause$2 = "O mapa WGP solicitado e a topologia AMDGPU ativa não concordaram.";
var cuGuidance$2 = "Atualize e revise o diagnóstico do CU se ele se repetir.";
var cuOperationFailed$2 = "A operação CU falhou.";
var current$2 = "ATUAL";
var details$2 = "Detalhes técnicos";
var detected$2 = "controle pronto";
var diagnosticCode$2 = "Código de diagnóstico";
var disableHighPoints$2 = "Desativar pontos >2000 MHz";
var disableService$2 = "Desativar serviço";
var disableServiceHint$2 = "Para o governador {name} e o remove da inicialização. A GPU mantém as frequências do driver até que um governador rode novamente.";
var disabled$2 = "Desativado";
var editProfile$2 = "Editar perfil";
var elapsed$2 = "Decorrido";
var enableHighPoints$2 = "Ativar pontos >2000 MHz";
var enableService$2 = "Ativar serviço";
var enableServiceHint$2 = "Inicia o governador {name} agora e a cada inicialização. Só um governador de GPU pode rodar por vez.";
var enabled$2 = "Habilitado";
var error$2 = "A alteração não pôde ser verificada";
var estimated$2 = "estimado";
var external$2 = "Topologia alterada fora do Acesso Rápido.";
var fan$2 = "VENTILADOR";
var fanBalanced$2 = "Equilibrado";
var fanBoost$2 = "Intenso";
var fanCause$2 = "O driver NCT, a rota hwmon, o canal PWM ou a leitura de gravação não estão disponíveis.";
var fanGuidance$2 = "Retorne o canal para Automático e tente novamente.";
var fanOperationFailed$2 = "A operação do ventilador falhou.";
var fanPresets$2 = "Predefinições";
var fanPresetsHint$2 = "Cada predefinição ajusta em conjunto as ventoinhas do sistema ativas, nunca PWM2 nem um conector marcado como bomba. As velocidades começam em 20 %.";
var fanQuiet$2 = "Silencioso";
var fanRpmObserved$2 = "RPM observadas";
var fanUnverified$2 = "fiação não verificada";
var fanWiring$2 = "PWM 2 é o canal padrão; confirme a fiação da bomba/ventilador antes de aplicar uma velocidade manual.";
var fans$2 = "Ventiladores";
var gameCpuNote$2 = "A CPU mantém o ajuste atual: o overclock só é confiável depois de um teste de estresse, que não pode rodar toda vez que um jogo abre.";
var gameNoProfile$2 = "Sem perfil: usa as configurações atuais";
var gameNotRunning$2 = "Abra um jogo para atribuir a ele um perfil próprio de GPU e ventiladores.";
var gameProfileActive$2 = "ATIVO";
var gameProfileApplied$2 = "Perfil do jogo aplicado";
var gameProfileNotApplied$2 = "O perfil do jogo não foi aplicado";
var gameProfileRestored$2 = "As configurações anteriores foram restauradas";
var gameProfileSave$2 = "Salvar para este jogo";
var gamesEmpty$2 = "Nenhum jogo salvo ainda.";
var gddr6Unavailable$2 = "Não detectado · aplique primeiro o patch SMU no modo Desktop.";
var governor$2 = "Governador";
var governorConflict$2 = "Cyan e Oberon estão ambos ativos. Pare um no modo Desktop.";
var governorMissing$2 = "Habilite Cyan ou Oberon no modo Desktop.";
var governorService$2 = "Serviço do governador";
var gpuAction$2 = "Atualize o status da GPU e verifique o governador ativo no modo Desktop.";
var gpuBusyCause$2 = "A GPU não está no estado inativo necessário para esta alteração do Oberon.";
var gpuBusyGuidance$2 = "Aguarde até que a GPU retorne a 1000 MHz e tente novamente.";
var gpuCause$2 = "O governador ativo ou o estado do hardware ativo não verificou a alteração solicitada.";
var gpuDbusAction$2 = "No modo Desktop, mantenha um governador ativo e espere que D-Bus mostre Connected.";
var gpuDbusCause$2 = "Cyan está parado, ainda iniciando, configurado incorretamente ou em conflito com Oberon.";
var gpuDbusFailed$2 = "Os controles reguladores da GPU não estão prontos.";
var gpuLive$2 = "GPU ativa";
var gpuOperationFailed$2 = "A operação GPU falhou.";
var gpuRangeAction$2 = "Atualize e escolha um dos perfis GPU ou pontos seguros exibidos atualmente.";
var gpuRangeCause$2 = "O ponto solicitado está fora da tabela segura informada pelo governador ativo.";
var gpuRangeFailed$2 = "O intervalo de GPU selecionado não é suportado agora.";
var gpuVoltage$2 = "Voltagem";
var helperAction$2 = "Reinstale o BC250 Control Center no modo Desktop e repare o acesso rápido.";
var helperCause$2 = "O auxiliar está ausente, possui propriedade raiz incorreta ou pode ser modificado por outro usuário.";
var helperFailed$2 = "O auxiliar BC250 protegido está ausente ou não é seguro.";
var hide$2 = "Ocultar detalhes";
var highFrequencyCyanOnly$2 = "Disponível apenas com o governor Cyan ativo.";
var highFrequencyPoints$2 = "Pontos TOML acima de 2000 MHz";
var highFrequencyPointsHint$2 = "Experimental. Não garante estabilidade e pode travar a tela ou o sistema. Isso só edita o arquivo TOML; não altera o intervalo de GPU ao vivo.";
var unlockFrequencies$2 = "Desbloquear frequências";
var inputVoltage$2 = "Entrada";
var install$2 = "Instalar serviço";
var installExactProfile$2 = "Somente o perfil exato aplicado e verificado durante esta inicialização será instalado.";
var keep$2 = "Mantenha a meta";
var layoutGrid$2 = "Grade";
var layoutList$2 = "Lista";
var likelyCause$2 = "Causa provável";
var liveRoutingUnchanged$2 = "O roteamento ao vivo não será alterado.";
var loadingCpu$2 = "Lendo auxiliar de CPU e telemetria…";
var loadingGpu$2 = "Lendo status da GPU…";
var loadingTopology$2 = "Lendo a topologia WGP…";
var manualApplyWarning$2 = "Testado sob stress como no desktop: passos de 100 MHz até à frequência detetada com esta escala fixa (cerca de 1–2 min). Se um passo falhar, o perfil detetado é reposto. Vigie a temperatura antes de instalar o serviço.";
var memory$2 = "MEMÓRIA";
var memoryAndVideo$2 = "Memória e vídeo";
var mode$2 = "Modo";
var monitoring$2 = "Monitoramento";
var more$2 = "Mais frequências";
var next$2 = "Próxima etapa";
var no$2 = "Não";
var oberonBusy$2 = "Aguarde até que a GPU retorne a 1000 MHz";
var oberonIdle$2 = "Apenas alterações inativas";
var oberonReady$2 = "Pronto para mudar";
var operationInProgress$2 = "Uma operação está em andamento; o status de GPU/CU volta quando terminar.";
var pending$2 = "pendente";
var perGameProfiles$2 = "Perfis por jogo";
var persistent$2 = "Persistente";
var personalization$2 = "Personalização";
var power$2 = "ENERGIA";
var profileBalanced$2 = "Equilibrado";
var profileBenchmark$2 = "Benchmark";
var profileGaming$2 = "Jogos";
var profileRecovery$2 = "Recuperação";
var protocolAction$2 = "Repare o acesso rápido no modo desktop e reinicie o Decky Loader.";
var protocolCause$2 = "Apenas parte do BC250 Control Center foi atualizada ou Decky manteve um processo de plugin mais antigo em execução.";
var protocolFailed$2 = "O Acesso Rápido e seu auxiliar são versões diferentes.";
var ramTotal$2 = "RAM total";
var ramUsed$2 = "RAM usada";
var readOnly$2 = "somente leitura";
var refreshInterval$2 = "Intervalo de atualização";
var refreshIntervalHint$2 = "Controla a frequência de atualização da aba Monitorização e dos sensores GDDR6. Não afeta a velocidade ao aplicar uma mudança.";
var remove$2 = "Remover serviço";
var removeGame$2 = "Remover";
var restore$2 = "Restaurar estado ativo";
var retryGuidance$2 = "Aguarde alguns segundos e tente novamente.";
var runAutomaticFirst$2 = "Execute a escala automática primeiro";
var safeCuMinimum$2 = "O Acesso Rápido mantém um mínimo seguro de 24 CU.";
var safeRange$2 = "intervalo validado";
var save$2 = "Salvar seleção";
var savedGames$2 = "Jogos salvos";
var sensorLayout$2 = "Layout dos sensores";
var serviceNotInstalled$2 = "Nenhum serviço de governador está instalado. Prepare um no modo Desktop.";
var serviceRemovedBootProfile$2 = "O serviço é removido; o perfil detectado permanece disponível durante esta inicialização.";
var serviceRunningBoot$2 = "Em execução · inicia com o sistema";
var serviceRunningNoBoot$2 = "Em execução · não inicia com o sistema";
var serviceStopped$2 = "Parado · desativado na inicialização";
var serviceStoppedBoot$2 = "Parado · ativo na inicialização";
var settingsTab$2 = "Configurações";
var snapshotWarning$2 = "O instantâneo CU compartilhado não pôde ser atualizado. Atualize antes de fazer outra alteração no CU.";
var speed$2 = "Velocidade PWM";
var stale$2 = "Os dados estão obsoletos";
var storage$2 = "ARMAZENAMENTO";
var storageTotal$2 = "Total";
var storageUsed$2 = "Usado";
var stressMissing$2 = "A dependência de estresse exigida pelo bc250-detect está ausente.";
var success$2 = "Alteração verificada";
var swapTotal$2 = "Swap total";
var swapUsed$2 = "Swap usado";
var target$2 = "CU destino";
var timeoutAction$2 = "Verifique o Modo Desktop para ver se há um processo em execução ou erro de serviço antes de tentar novamente.";
var timeoutCause$2 = "Um auxiliar, serviço, leitura de hardware ou kit de ferramentas externo parou de responder.";
var timeoutFailed$2 = "A operação ultrapassou o limite de tempo de segurança.";
var topologyUnavailable$2 = "Topologia WGP indisponível.";
var totalPower$2 = "Potência total";
var ttmLimit$2 = "Limite de TTM";
var unavailable$2 = "indisponível";
var unchanged$2 = "Sem alteração";
var unknownCause$2 = "O Acesso Rápido recebeu uma falha que ainda não corresponde a um componente conhecido.";
var usage$2 = "Uso";
var voltageApplyPoints$2 = "Aplicar pontos";
var voltageConfirm$2 = "O governador Cyan reinicia para ler a nova curva e depois o seu intervalo de frequência atual é restaurado. Teste a estabilidade antes de confiar nela.";
var voltageCustom$2 = "Personalizado";
var voltageDiscard$2 = "Descartar";
var voltageGovernor$2 = "Governor";
var voltageHint$2 = "Só acrescenta tensão aos pontos a partir de 2000 MHz. Abaixo, ajuste um ponto em passos de 5 mV; o valor do governador é o mínimo.";
var voltageLab$2 = "Laboratório de tensão";
var voltageNeedsCyan$2 = "Inicie o governador Cyan para alterar a curva de tensão.";
var vramApply$2 = "Aplicar VRAM";
var vramApplyDescription$2 = "Grava a alocação de VRAM diretamente na CMOS. A velocidade do clock e os tempos de memória não são alterados.";
var vramCurrentSize$2 = "Tamanho atual";
var vramPartition$2 = "PARTIÇÃO DE VRAM";
var vramPending$2 = "Alteração pendente";
var vramRebootRequired$2 = "Aplicado após a próxima reinicialização.";
var vramUnavailable$2 = "O particionamento de VRAM não está disponível neste sistema.";
var vrmUnavailable$2 = "Não detectado · consulte o guia do sensor de alimentação.";
var yes$2 = "Sim";
var serviceStarting$2 = "A iniciar ou a falhar ao iniciar · a tentar de novo";
var governorStopped$2 = "O serviço do governor não está em execução. Use Ativar serviço abaixo.";
var governorUnresponsive$2 = "O Cyan não responde (a leitura de uso \"process\" bloqueia-o com um jogo aberto). Os controlos de intervalo vão falhar até responder; mude a Leitura de uso para busy-flag.";
var compatStaged$2 = "O Cyan não está em execução: a alteração é guardada e o Cyan reinicia com ela (se estiver ativado) ou usa-a no próximo arranque.";
var cpuPresetBoardAverage$2 = "Placa média";
var cpuPresetMidPoint$2 = "Ponto médio";
var cpuPresetSafeMaximum$2 = "Máximo seguro";
var cuKernelManaged$2 = "O kernel BC-250 gere as Compute Units (bc250_cc_write_mode=3) e desbloqueou-as todas no arranque. Este separador é só de leitura; desative o desbloqueio pelo kernel no Modo Desktop para alterar o encaminhamento.";
var cpuMonitorApplying$2 = "Aguarde: o overclock da CPU a {target} MHz está a ser aplicado e testado. Vigie as temperaturas enquanto decorre.";
var cpuCoreLabel$2 = "Núcleo";
var cpuCoreLocked$2 = "Bloqueado";
var cpuCoresSummary$2 = "{active}/{total} núcleos · {threads} threads";
var cpuNow$2 = "Frequência atual";
var cpuTemperature$2 = "Temperatura";
var cpuOcTitle$2 = "Overclock";
var cpuEstimatedVid$2 = "VID estimado";
var cpuOnBoot$2 = "Aplicado no arranque";
var cpuModeBoot$2 = "Serviço de arranque";
var cpuThermalLimit$2 = "Limite térmico";
var gpuDetails$2 = "Detalhes";
var gpuActiveRange$2 = "Intervalo ativo";
var gpuValidatedRange$2 = "Intervalo validado";
var gpuMemoryClock$2 = "Relógio da memória";
var gpuSocClock$2 = "Relógio do SoC";
var gpuFabricClock$2 = "Relógio do fabric";
var gddr6Monitoring$2 = "Monitorização da GDDR6";
var gddr6MonitoringHint$2 = "Lê a temperatura de cada chip de memória através da SMU enquanto estiver ligada, 10 minutos no máximo; depois desliga-se sozinha, como na app de desktop. A SMU é partilhada com o governor da GPU e o overclock da CPU.";
var gddr6Off$2 = "Monitorização desligada";
var gddr6LiveButton$2 = "Monitorizar em direto";
var gddr6LiveLeft$2 = "Em direto · faltam {minutes} min";
var gddr6PatchButton$2 = "Aplicar patch GDDR6 (este arranque)";
var gddr6PatchTitle$2 = "Aplicar o patch de temperatura GDDR6?";
var gddr6PatchConfirm$2 = "Escreve na SMU o patch revisto do bc250-memory-temperature para ler as temperaturas da memória, até ao próximo reinício. É engenharia inversa e, segundo o próprio autor, não está totalmente verificado: um estado errado pode perturbar o tráfego da GDDR6 e causar instabilidade ou um bloqueio. Só para firmware P3.0; espera se o governor da GPU estiver a arrancar.";
var gddr6PatchOk$2 = "Aplicar patch";
var gddr6PatchInactive$2 = "O patch GDDR6 não está aplicado neste arranque.";
var gddr6Patching$2 = "A aplicar o patch GDDR6…";
var memoryMonitoring$2 = "Monitorização da memória";
var ttmTitle$2 = "LIMITE DE MEMÓRIA DA GPU";
var ttmHelp$2 = "Quanta memória do sistema a GPU pode usar além da VRAM (GTT). Jogos que esgotam a VRAM passam a usá-la.";
var ttmNow$2 = "GTT agora";
var ttmNextBoot$2 = "Próxima inicialização";
var ttmKernelDefault$2 = "Padrão do kernel";
var ttmSetElsewhereShort$2 = "definido por outro";
var ttmSetElsewhere$2 = "Este limite foi definido fora do Control Center e fica como está.";
var ttmReading$2 = "Lendo o limite de memória da GPU…";
var ttmUnavailable$2 = "O limite de memória da GPU não pode ser definido neste sistema.";
var ttmApply$2 = "Aplicar limite";
var ttmApplyDescription$2 = "Salvo como argumento de inicialização do kernel, o mesmo que o aplicativo de desktop usa. No Bazzite, o rpm-ostree cria uma nova implantação, o que pode levar um minuto.";
var ttmGttOverride$2 = "amdgpu.gttsize={value} está definido e substitui este limite; remova-o primeiro.";
var ttmLegacy$2 = "Uma versão anterior do Control Center reaplica um limite a cada inicialização; aplique ou restaure uma vez para movê-lo para o argumento de inicialização.";
var ttmVramPending$2 = "Há um novo tamanho de VRAM pendente: a próxima inicialização terá {size} de memória do sistema, então limites maiores não são oferecidos.";
var vramTtmConflict$2 = "O limite de memória da GPU definido para a próxima inicialização ({limit}) é maior que os {size} de memória do sistema que este tamanho de VRAM deixa. Reduza o limite depois.";
var ttmFailed$2 = "Não foi possível alterar o limite de memória da GPU.";
var ttmCause$2 = "Este sistema não consegue manter o argumento de inicialização, outra ferramenta já definiu o limite, ou o carregador de inicialização ou o rpm-ostree recusou a alteração.";
var ttmAction$2 = "Leia o motivo em Limite de memória da GPU e tente de novo quando o carregador de inicialização ou o rpm-ostree estiver livre.";
var gpuResets$2 = "Reinícios da GPU";
var gpuResetsNone$2 = "Nenhum desde o arranque";
var gpuResetsHint$2 = "O registo do kernel mostra que a GPU bloqueou desde que o sistema arrancou. Os detalhes estão em GPU › Detalhes.";
var privilegeFailed$2 = "O acesso rápido não está sendo executado com permissões de root.";
var privilegeAction$2 = "Reinicie o Decky Loader; se repetir, reinstale o acesso rápido no modo Desktop.";
var contextFailed$2 = "Este sistema não pode executar o acesso rápido.";
var contextAction$2 = "Use o BC250 Control Center no modo Desktop neste sistema.";
var hardwareFailed$2 = "O hardware BC-250 não foi detectado.";
var hardwareAction$2 = "Reinicie com o kernel BC250 e verifique se a GPU (1002:13fe) aparece.";
var requestFailed$2 = "O painel pediu um valor que não é oferecido.";
var requestAction$2 = "Feche e reabra o acesso rápido e escolha um dos valores exibidos.";
var internalFailed$2 = "O auxiliar parou inesperadamente.";
var internalAction$2 = "Tente mais uma vez; se repetir, copie os detalhes para o suporte.";
var backendFailed$2 = "O backend do plugin encontrou um erro inesperado.";
var noResponseFailed$2 = "O backend do plugin não respondeu.";
var noResponseAction$2 = "Feche e reabra o acesso rápido; se repetir, reinicie o Decky Loader.";
var gpuServiceFailed$2 = "O serviço do governador da GPU não mudou.";
var gpuServiceAction$2 = "No modo Desktop, mantenha apenas um governador ativado e verifique o estado do serviço.";
var gpuConflictFailed$2 = "Cyan e Oberon estão ativos ao mesmo tempo.";
var gpuVerifyFailed$2 = "A GPU não confirmou a alteração.";
var gpuVoltageFailed$2 = "A curva de tensão da GPU não foi alterada.";
var gpuBusyFailed$2 = "A GPU não está ociosa.";
var cuKernelFailed$2 = "O kernel gerencia as Compute Units.";
var cuKernelAction$2 = "Desative o desbloqueio de CU do kernel no modo Desktop para alterar o roteamento aqui.";
var fanExternalFailed$2 = "A ventoinha foi entregue a outro programa.";
var fanExternalAction$2 = "Primeiro retome o controle na página Ventoinhas do Desktop.";
var cpuServiceFailed$2 = "O serviço de inicialização da CPU não mudou.";
var cpuServiceAction$2 = "Instale-o somente depois que o perfil exato passar no teste ao vivo nesta inicialização.";
var vramFailed$2 = "Não foi possível alterar o tamanho da VRAM.";
var vramAction$2 = "Escolha um dos tamanhos oferecidos; se repetir, aplique-o no modo Desktop.";
var gddr6Failed$2 = "O patch de temperatura GDDR6 não foi aplicado.";
var gddr6Action$2 = "Ele precisa do firmware P3.0 e de um governador da GPU que já terminou de iniciar.";
var gameProfilesFailed$2 = "O perfil por jogo não foi salvo.";
var gameProfilesAction$2 = "Remova um jogo que você não joga mais e salve novamente.";
var desktopCode$2 = "Código do Desktop";
var exitStatus$2 = "Código de saída";
var copyDetails$2 = "Copiar detalhes";
var copied$2 = "Detalhes copiados";
var copyFailed$2 = "Copiar não está disponível aqui";
var pythonAction$2 = "O auxiliar precisa do Python 3.11 ou mais recente; atualize o sistema e reinstale no modo Desktop.";
var fanModeFirmware$2 = "BIOS";
var fanModeFixed$2 = "Fixa";
var fanModeCurve$2 = "Curva";
var fanModeMix$2 = "Mistura";
var fanPump$2 = "Bomba";
var fanStopped$2 = "Ventoinha parada";
var fanServiceDrives$2 = "O serviço de ventoinhas do ambiente de trabalho controla este conector. Uma velocidade definida aqui pausa-o até o retomares.";
var fanPumpFloor$2 = "Este conector aciona uma bomba: nunca desce abaixo de 30 %.";
var fanResume$2 = "Retomar serviço de ventoinhas";
var sleepTab$2 = "Suspensão";
var sleepTitle$2 = "SUSPENSÃO NATIVA";
var sleepStatus$2 = "ESTADO DA INICIALIZAÇÃO";
var sleepMode$2 = "MODO DO BOTÃO SUSPENDER";
var sleepPowerOff$2 = "COMPORTAMENTO AO DESLIGAR";
var sleepHibernateDisk$2 = "DESLIGAMENTO DA HIBERNAÇÃO S4";
var sleepActions$2 = "AÇÕES RÁPIDAS";
var sleepNotInstalled$2 = "bc250-native-sleep não está instalado";
var sleepInstallHint$2 = "Instale em BC250 Control Center → Configurações adicionais → Compatibilidade → Sistema.";
var sleepLoading$2 = "Verificando bc250-native-sleep…";
var sleepModeS3$2 = "S3";
var sleepModeS4$2 = "S4";
var sleepModePause$2 = "Pausa";
var sleepDescS3$2 = "ACPI S3 (~10 W): suspende em menos de 1 s e retoma em cerca de 6–15 s. Mantém o jogo e a sessão ativos.";
var sleepDescS4$2 = "Hibernação S4 (~5,5 W): salva a RAM no disco e desliga. Mantém todos os núcleos desbloqueados.";
var sleepDescPause$2 = "Pausa rápida: congela o jogo (SIGSTOP), silencia o áudio, coloca a TV em modo de espera e reduz a rotação das ventoinhas (proteção a 65 °C). Retomada imediata com todos os núcleos.";
var sleepUnlockedWarn$2 = "Com 8 núcleos desbloqueados, o S3 retoma com 6 até o próximo reinício. Use S4 ou Pausa rápida para manter os 8.";
var sleepShutdownDefault$2 = "Normal";
var sleepShutdownWake$2 = "Ativação por USB";
var sleepShutdownDefaultDesc$2 = "Desligamento S5 padrão com ativação por GPE desabilitada para evitar que a placa ligue sozinha.";
var sleepShutdownWakeDesc$2 = "Usa S4 com zram (~5 W). É possível ligar a placa com um controle com fio ou um receptor de 2,4 GHz em uma porta azul USB 3.0.";
var sleepDiskPlatform$2 = "Plataforma";
var sleepDiskShutdown$2 = "Desligar";
var sleepDiskDesc$2 = "Selecione «Desligar» se o modo «Plataforma» do ACPI mantiver as ventoinhas ou os LEDs ligados após hibernar.";
var sleepNow$2 = "Suspender";
var sleepHibernateNow$2 = "Hibernar (S4)";
var sleepPauseNow$2 = "Pausa rápida";
var sleepResumeNow$2 = "Retomar pausa";
var sleepReady$2 = "Pronto";
var sleepOff$2 = "Inativo";
var sleepThreads$2 = "Threads da CPU";
var sleepModule$2 = "Módulo bc250_pm";
var pt = {
	sleepDiskStorage: sleepDiskStorage$2,
	sleepEightCores: sleepEightCores$2,
	sleepInstant: sleepInstant$2,
	sleepHibernateStatus: sleepHibernateStatus$2,
	waitingForSample: waitingForSample$2,
	accentBlue: accentBlue$2,
	accentColor: accentColor$2,
	accentCyan: accentCyan$2,
	accentGreen: accentGreen$2,
	accentOrange: accentOrange$2,
	accentPurple: accentPurple$2,
	accentWhite: accentWhite$2,
	aceHint: aceHint$2,
	aceInUse: aceInUse$2,
	aceMeasuring: aceMeasuring$2,
	advanced: advanced$2,
	allSensors: allSensors$2,
	apply: apply$2,
	applyAutomatically: applyAutomatically$2,
	applyChanges: applyChanges$2,
	assignProfile: assignProfile$2,
	automatic: automatic$2,
	automaticApplyWarning: automaticApplyWarning$2,
	board: board$2,
	boardSetup: boardSetup$2,
	busyAction: busyAction$2,
	busyCause: busyCause$2,
	busyFailed: busyFailed$2,
	cancel: cancel$2,
	channel: channel$2,
	close: close$2,
	compatApply: compatApply$2,
	compatConfirm: compatConfirm$2,
	compatFixFrequency: compatFixFrequency$2,
	compatFixMetrics: compatFixMetrics$2,
	compatHint: compatHint$2,
	compatNeedsCyan: compatNeedsCyan$2,
	compatProcessWarning: compatProcessWarning$2,
	compatSetMethod: compatSetMethod$2,
	compatTitle: compatTitle$2,
	compatTemperature: compatTemperature$2,
	compatUsage: compatUsage$2,
	compute: compute$2,
	controller: controller$2,
	cpuApplyAuto: cpuApplyAuto$2,
	cpuApplyManual: cpuApplyManual$2,
	cpuApplying: cpuApplying$2,
	cpuCause: cpuCause$2,
	cpuDetectHelp: cpuDetectHelp$2,
	cpuDetected: cpuDetected$2,
	cpuFrequency: cpuFrequency$2,
	cpuGuidance: cpuGuidance$2,
	cpuHelperUnavailable: cpuHelperUnavailable$2,
	cpuLiveClock: cpuLiveClock$2,
	cpuManual: cpuManual$2,
	cpuManualHelp: cpuManualHelp$2,
	cpuNeedsDetection: cpuNeedsDetection$2,
	cpuOperationFailed: cpuOperationFailed$2,
	cpuPleaseWait: cpuPleaseWait$2,
	cpuScale: cpuScale$2,
	cpuStatusUnavailable: cpuStatusUnavailable$2,
	cpuTarget: cpuTarget$2,
	cpuTrial: cpuTrial$2,
	cpuVerifyAction: cpuVerifyAction$2,
	cpuVerifyCause: cpuVerifyCause$2,
	cpuVerifyFailed: cpuVerifyFailed$2,
	cpuVidCeiling: cpuVidCeiling$2,
	cpuVoltage: cpuVoltage$2,
	cuBackendAction: cuBackendAction$2,
	cuBackendCause: cuBackendCause$2,
	cuBackendFailed: cuBackendFailed$2,
	cuCause: cuCause$2,
	cuGuidance: cuGuidance$2,
	cuOperationFailed: cuOperationFailed$2,
	current: current$2,
	details: details$2,
	detected: detected$2,
	diagnosticCode: diagnosticCode$2,
	disableHighPoints: disableHighPoints$2,
	disableService: disableService$2,
	disableServiceHint: disableServiceHint$2,
	disabled: disabled$2,
	editProfile: editProfile$2,
	elapsed: elapsed$2,
	enableHighPoints: enableHighPoints$2,
	enableService: enableService$2,
	enableServiceHint: enableServiceHint$2,
	enabled: enabled$2,
	error: error$2,
	estimated: estimated$2,
	external: external$2,
	fan: fan$2,
	fanBalanced: fanBalanced$2,
	fanBoost: fanBoost$2,
	fanCause: fanCause$2,
	fanGuidance: fanGuidance$2,
	fanOperationFailed: fanOperationFailed$2,
	fanPresets: fanPresets$2,
	fanPresetsHint: fanPresetsHint$2,
	fanQuiet: fanQuiet$2,
	fanRpmObserved: fanRpmObserved$2,
	fanUnverified: fanUnverified$2,
	fanWiring: fanWiring$2,
	fans: fans$2,
	gameCpuNote: gameCpuNote$2,
	gameNoProfile: gameNoProfile$2,
	gameNotRunning: gameNotRunning$2,
	gameProfileActive: gameProfileActive$2,
	gameProfileApplied: gameProfileApplied$2,
	gameProfileNotApplied: gameProfileNotApplied$2,
	gameProfileRestored: gameProfileRestored$2,
	gameProfileSave: gameProfileSave$2,
	gamesEmpty: gamesEmpty$2,
	gddr6Unavailable: gddr6Unavailable$2,
	governor: governor$2,
	governorConflict: governorConflict$2,
	governorMissing: governorMissing$2,
	governorService: governorService$2,
	gpuAction: gpuAction$2,
	gpuBusyCause: gpuBusyCause$2,
	gpuBusyGuidance: gpuBusyGuidance$2,
	gpuCause: gpuCause$2,
	gpuDbusAction: gpuDbusAction$2,
	gpuDbusCause: gpuDbusCause$2,
	gpuDbusFailed: gpuDbusFailed$2,
	gpuLive: gpuLive$2,
	gpuOperationFailed: gpuOperationFailed$2,
	gpuRangeAction: gpuRangeAction$2,
	gpuRangeCause: gpuRangeCause$2,
	gpuRangeFailed: gpuRangeFailed$2,
	gpuVoltage: gpuVoltage$2,
	helperAction: helperAction$2,
	helperCause: helperCause$2,
	helperFailed: helperFailed$2,
	hide: hide$2,
	highFrequencyCyanOnly: highFrequencyCyanOnly$2,
	highFrequencyPoints: highFrequencyPoints$2,
	highFrequencyPointsHint: highFrequencyPointsHint$2,
	unlockFrequencies: unlockFrequencies$2,
	inputVoltage: inputVoltage$2,
	install: install$2,
	installExactProfile: installExactProfile$2,
	keep: keep$2,
	layoutGrid: layoutGrid$2,
	layoutList: layoutList$2,
	likelyCause: likelyCause$2,
	liveRoutingUnchanged: liveRoutingUnchanged$2,
	loadingCpu: loadingCpu$2,
	loadingGpu: loadingGpu$2,
	loadingTopology: loadingTopology$2,
	manualApplyWarning: manualApplyWarning$2,
	memory: memory$2,
	memoryAndVideo: memoryAndVideo$2,
	mode: mode$2,
	monitoring: monitoring$2,
	more: more$2,
	next: next$2,
	no: no$2,
	oberonBusy: oberonBusy$2,
	oberonIdle: oberonIdle$2,
	oberonReady: oberonReady$2,
	operationInProgress: operationInProgress$2,
	pending: pending$2,
	perGameProfiles: perGameProfiles$2,
	persistent: persistent$2,
	personalization: personalization$2,
	power: power$2,
	profileBalanced: profileBalanced$2,
	profileBenchmark: profileBenchmark$2,
	profileGaming: profileGaming$2,
	profileRecovery: profileRecovery$2,
	protocolAction: protocolAction$2,
	protocolCause: protocolCause$2,
	protocolFailed: protocolFailed$2,
	ramTotal: ramTotal$2,
	ramUsed: ramUsed$2,
	readOnly: readOnly$2,
	refreshInterval: refreshInterval$2,
	refreshIntervalHint: refreshIntervalHint$2,
	remove: remove$2,
	removeGame: removeGame$2,
	restore: restore$2,
	retryGuidance: retryGuidance$2,
	runAutomaticFirst: runAutomaticFirst$2,
	safeCuMinimum: safeCuMinimum$2,
	safeRange: safeRange$2,
	save: save$2,
	savedGames: savedGames$2,
	sensorLayout: sensorLayout$2,
	serviceNotInstalled: serviceNotInstalled$2,
	serviceRemovedBootProfile: serviceRemovedBootProfile$2,
	serviceRunningBoot: serviceRunningBoot$2,
	serviceRunningNoBoot: serviceRunningNoBoot$2,
	serviceStopped: serviceStopped$2,
	serviceStoppedBoot: serviceStoppedBoot$2,
	settingsTab: settingsTab$2,
	snapshotWarning: snapshotWarning$2,
	speed: speed$2,
	stale: stale$2,
	storage: storage$2,
	storageTotal: storageTotal$2,
	storageUsed: storageUsed$2,
	stressMissing: stressMissing$2,
	success: success$2,
	swapTotal: swapTotal$2,
	swapUsed: swapUsed$2,
	target: target$2,
	timeoutAction: timeoutAction$2,
	timeoutCause: timeoutCause$2,
	timeoutFailed: timeoutFailed$2,
	topologyUnavailable: topologyUnavailable$2,
	totalPower: totalPower$2,
	ttmLimit: ttmLimit$2,
	unavailable: unavailable$2,
	unchanged: unchanged$2,
	unknownCause: unknownCause$2,
	usage: usage$2,
	voltageApplyPoints: voltageApplyPoints$2,
	voltageConfirm: voltageConfirm$2,
	voltageCustom: voltageCustom$2,
	voltageDiscard: voltageDiscard$2,
	voltageGovernor: voltageGovernor$2,
	voltageHint: voltageHint$2,
	voltageLab: voltageLab$2,
	voltageNeedsCyan: voltageNeedsCyan$2,
	vramApply: vramApply$2,
	vramApplyDescription: vramApplyDescription$2,
	vramCurrentSize: vramCurrentSize$2,
	vramPartition: vramPartition$2,
	vramPending: vramPending$2,
	vramRebootRequired: vramRebootRequired$2,
	vramUnavailable: vramUnavailable$2,
	vrmUnavailable: vrmUnavailable$2,
	yes: yes$2,
	serviceStarting: serviceStarting$2,
	governorStopped: governorStopped$2,
	governorUnresponsive: governorUnresponsive$2,
	compatStaged: compatStaged$2,
	cpuPresetBoardAverage: cpuPresetBoardAverage$2,
	cpuPresetMidPoint: cpuPresetMidPoint$2,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$2,
	cuKernelManaged: cuKernelManaged$2,
	cpuMonitorApplying: cpuMonitorApplying$2,
	cpuCoreLabel: cpuCoreLabel$2,
	cpuCoreLocked: cpuCoreLocked$2,
	cpuCoresSummary: cpuCoresSummary$2,
	cpuNow: cpuNow$2,
	cpuTemperature: cpuTemperature$2,
	cpuOcTitle: cpuOcTitle$2,
	cpuEstimatedVid: cpuEstimatedVid$2,
	cpuOnBoot: cpuOnBoot$2,
	cpuModeBoot: cpuModeBoot$2,
	cpuThermalLimit: cpuThermalLimit$2,
	gpuDetails: gpuDetails$2,
	gpuActiveRange: gpuActiveRange$2,
	gpuValidatedRange: gpuValidatedRange$2,
	gpuMemoryClock: gpuMemoryClock$2,
	gpuSocClock: gpuSocClock$2,
	gpuFabricClock: gpuFabricClock$2,
	gddr6Monitoring: gddr6Monitoring$2,
	gddr6MonitoringHint: gddr6MonitoringHint$2,
	gddr6Off: gddr6Off$2,
	gddr6LiveButton: gddr6LiveButton$2,
	gddr6LiveLeft: gddr6LiveLeft$2,
	gddr6PatchButton: gddr6PatchButton$2,
	gddr6PatchTitle: gddr6PatchTitle$2,
	gddr6PatchConfirm: gddr6PatchConfirm$2,
	gddr6PatchOk: gddr6PatchOk$2,
	gddr6PatchInactive: gddr6PatchInactive$2,
	gddr6Patching: gddr6Patching$2,
	memoryMonitoring: memoryMonitoring$2,
	ttmTitle: ttmTitle$2,
	ttmHelp: ttmHelp$2,
	ttmNow: ttmNow$2,
	ttmNextBoot: ttmNextBoot$2,
	ttmKernelDefault: ttmKernelDefault$2,
	ttmSetElsewhereShort: ttmSetElsewhereShort$2,
	ttmSetElsewhere: ttmSetElsewhere$2,
	ttmReading: ttmReading$2,
	ttmUnavailable: ttmUnavailable$2,
	ttmApply: ttmApply$2,
	ttmApplyDescription: ttmApplyDescription$2,
	ttmGttOverride: ttmGttOverride$2,
	ttmLegacy: ttmLegacy$2,
	ttmVramPending: ttmVramPending$2,
	vramTtmConflict: vramTtmConflict$2,
	ttmFailed: ttmFailed$2,
	ttmCause: ttmCause$2,
	ttmAction: ttmAction$2,
	gpuResets: gpuResets$2,
	gpuResetsNone: gpuResetsNone$2,
	gpuResetsHint: gpuResetsHint$2,
	privilegeFailed: privilegeFailed$2,
	privilegeAction: privilegeAction$2,
	contextFailed: contextFailed$2,
	contextAction: contextAction$2,
	hardwareFailed: hardwareFailed$2,
	hardwareAction: hardwareAction$2,
	requestFailed: requestFailed$2,
	requestAction: requestAction$2,
	internalFailed: internalFailed$2,
	internalAction: internalAction$2,
	backendFailed: backendFailed$2,
	noResponseFailed: noResponseFailed$2,
	noResponseAction: noResponseAction$2,
	gpuServiceFailed: gpuServiceFailed$2,
	gpuServiceAction: gpuServiceAction$2,
	gpuConflictFailed: gpuConflictFailed$2,
	gpuVerifyFailed: gpuVerifyFailed$2,
	gpuVoltageFailed: gpuVoltageFailed$2,
	gpuBusyFailed: gpuBusyFailed$2,
	cuKernelFailed: cuKernelFailed$2,
	cuKernelAction: cuKernelAction$2,
	fanExternalFailed: fanExternalFailed$2,
	fanExternalAction: fanExternalAction$2,
	cpuServiceFailed: cpuServiceFailed$2,
	cpuServiceAction: cpuServiceAction$2,
	vramFailed: vramFailed$2,
	vramAction: vramAction$2,
	gddr6Failed: gddr6Failed$2,
	gddr6Action: gddr6Action$2,
	gameProfilesFailed: gameProfilesFailed$2,
	gameProfilesAction: gameProfilesAction$2,
	desktopCode: desktopCode$2,
	exitStatus: exitStatus$2,
	copyDetails: copyDetails$2,
	copied: copied$2,
	copyFailed: copyFailed$2,
	pythonAction: pythonAction$2,
	fanModeFirmware: fanModeFirmware$2,
	fanModeFixed: fanModeFixed$2,
	fanModeCurve: fanModeCurve$2,
	fanModeMix: fanModeMix$2,
	fanPump: fanPump$2,
	fanStopped: fanStopped$2,
	fanServiceDrives: fanServiceDrives$2,
	fanPumpFloor: fanPumpFloor$2,
	fanResume: fanResume$2,
	sleepTab: sleepTab$2,
	sleepTitle: sleepTitle$2,
	sleepStatus: sleepStatus$2,
	sleepMode: sleepMode$2,
	sleepPowerOff: sleepPowerOff$2,
	sleepHibernateDisk: sleepHibernateDisk$2,
	sleepActions: sleepActions$2,
	sleepNotInstalled: sleepNotInstalled$2,
	sleepInstallHint: sleepInstallHint$2,
	sleepLoading: sleepLoading$2,
	sleepModeS3: sleepModeS3$2,
	sleepModeS4: sleepModeS4$2,
	sleepModePause: sleepModePause$2,
	sleepDescS3: sleepDescS3$2,
	sleepDescS4: sleepDescS4$2,
	sleepDescPause: sleepDescPause$2,
	sleepUnlockedWarn: sleepUnlockedWarn$2,
	sleepShutdownDefault: sleepShutdownDefault$2,
	sleepShutdownWake: sleepShutdownWake$2,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$2,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$2,
	sleepDiskPlatform: sleepDiskPlatform$2,
	sleepDiskShutdown: sleepDiskShutdown$2,
	sleepDiskDesc: sleepDiskDesc$2,
	sleepNow: sleepNow$2,
	sleepHibernateNow: sleepHibernateNow$2,
	sleepPauseNow: sleepPauseNow$2,
	sleepResumeNow: sleepResumeNow$2,
	sleepReady: sleepReady$2,
	sleepOff: sleepOff$2,
	sleepThreads: sleepThreads$2,
	sleepModule: sleepModule$2
};

var sleepDiskStorage$1 = "На диск";
var sleepEightCores$1 = "8 ядер";
var sleepInstant$1 = "Мгновенно";
var sleepHibernateStatus$1 = "Гибернация S4";
var waitingForSample$1 = "Ожидание показаний";
var accentBlue$1 = "Синий";
var accentColor$1 = "Цвет акцента";
var accentCyan$1 = "Голубой";
var accentGreen$1 = "Зелёный";
var accentOrange$1 = "Оранжевый";
var accentPurple$1 = "Фиолетовый";
var accentWhite$1 = "Белый";
var aceHint$1 = "Время на вычислительных очередях, по данным amdgpu, с любым драйвером: Mesa от MastaG (async compute включён по умолчанию) или сборка GFX1013 из приложения. Растёт, только когда игра действительно использует async compute.";
var aceInUse$1 = "Async compute (ACE) используется";
var aceMeasuring$1 = "Измерение…";
var advanced$1 = "Дополнительно";
var allSensors$1 = "Все";
var apply$1 = "Применить";
var applyAutomatically$1 = "Применять при запуске игры";
var applyChanges$1 = "Применить изменения";
var assignProfile$1 = "Назначить профиль";
var automatic$1 = "Автоматический";
var automaticApplyWarning$1 = "bc250-detect проверит CPU под нагрузкой, определит масштаб и применит только найденный результат. Следите за температурой и стабильностью.";
var board$1 = "Плата";
var boardSetup$1 = "Настройка платы";
var busyAction$1 = "Дождитесь завершения текущей операции, обновите ее и повторите попытку.";
var busyCause$1 = "Предыдущая печатная машина, рабочий процесс рабочего стола или внешний набор инструментов по-прежнему сохраняют аппаратную блокировку.";
var busyFailed$1 = "Другая операция BC250 все еще выполняется.";
var cancel$1 = "Отмена";
var channel$1 = "Канал PWM";
var close$1 = "Уволить";
var compatApply$1 = "Применить совместимость";
var compatConfirm$1 = "Cyan перезапустится, чтобы применить это. Если он отвечал, текущий диапазон частот будет восстановлен.";
var compatFixFrequency$1 = "Исправить частоты";
var compatFixMetrics$1 = "Исправить метрики";
var compatHint$1 = "Трогайте это только если показания выше выглядят неверно.";
var compatNeedsCyan$1 = "Установите Cyan (или остановите Oberon) в режиме рабочего стола, чтобы изменить это.";
var compatProcessWarning$1 = "Чтение process перебирает каждый открытый файл каждой программы. Пока открыта игра, Cyan перестаёт отвечать: диапазон, точки +2000 МГц и лаборатория напряжения не работают, пока игра не закроется. busy-flag — значение по умолчанию.";
var compatSetMethod$1 = "Метод governor";
var compatTitle$1 = "Совместимость";
var compatTemperature$1 = "Чтение температуры";
var compatUsage$1 = "Чтение загрузки";
var compute$1 = "ВЫЧИСЛИТЕЛЬНЫЕ БЛОКИ";
var controller$1 = "Контроллер";
var cpuApplyAuto$1 = "Применить OC · автоматическое масштабирование";
var cpuApplyManual$1 = "Применить OC · ручная шкала";
var cpuApplying$1 = "Применение разгона CPU";
var cpuCause$1 = "Детектор, зависимость стресса, помощник SMU или выбранный профиль не завершились безопасно.";
var cpuDetectHelp$1 = "Калибруется под нагрузкой и получает точный результат";
var cpuDetected$1 = "Обнаруженная конфигурация";
var cpuFrequency$1 = "Целевая частота";
var cpuGuidance$1 = "Просмотрите проверенный профиль в режиме рабочего стола.";
var cpuHelperUnavailable$1 = "Защищенный помощник CPU недоступен.";
var cpuLiveClock$1 = "Живая частота";
var cpuManual$1 = "Ручная шкала";
var cpuManualHelp$1 = "Требуется автоматическое обнаружение на этой частоте";
var cpuNeedsDetection$1 = "Запустите временное обнаружение перед применением или сохранением профиля.";
var cpuOperationFailed$1 = "Не удалось выполнить операцию CPU.";
var cpuPleaseWait$1 = "Пожалуйста, подождите · тест идет";
var cpuScale$1 = "масштаб SMU";
var cpuStatusUnavailable$1 = "Не удалось прочитать состояние защищенного CPU.";
var cpuTarget$1 = "Цель";
var cpuTrial$1 = "Детектор SMU · температурный предел";
var cpuVerifyAction$1 = "Запустите автоматическое определение именно этой частоты в текущей загрузке перед ее сохранением.";
var cpuVerifyCause$1 = "Свидетельство детектора той же загрузки отсутствует или не соответствует запрошенной частоте и масштабу.";
var cpuVerifyFailed$1 = "Не удалось проверить результат CPU.";
var cpuVidCeiling$1 = "1325 мВ — это абсолютный потолок, а не рекомендуемая цель. Компания Upstream рекомендует оставаться ниже 1300 мВ.";
var cpuVoltage$1 = "Максимальный VID";
var cuBackendAction$1 = "Подготовьте UMR в режиме рабочего стола, а затем снова синхронизируйте действующую карту CU.";
var cuBackendCause$1 = "UMR, его база данных GPU или живой менеджер не соответствуют работающему стеку.";
var cuBackendFailed$1 = "Серверная часть Compute Units не готова.";
var cuCause$1 = "Запрошенная карта WGP и действующая топология AMDGPU не согласовались.";
var cuGuidance$1 = "Обновите и просмотрите диагностику CU, если она повторяется.";
var cuOperationFailed$1 = "Не удалось выполнить операцию CU.";
var current$1 = "ТЕКУЩЕЕ";
var details$1 = "Технические детали";
var detected$1 = "управление готово";
var diagnosticCode$1 = "Диагностический код";
var disableHighPoints$1 = "Отключить точки >2000 МГц";
var disableService$1 = "Отключить службу";
var disableServiceHint$1 = "Останавливает регулятор {name} и убирает его из автозагрузки. GPU работает на частотах драйвера, пока регулятор снова не запустится.";
var disabled$1 = "Отключено";
var editProfile$1 = "Изменить профиль";
var elapsed$1 = "Прошедшее";
var enableHighPoints$1 = "Включить точки >2000 МГц";
var enableService$1 = "Включить службу";
var enableServiceHint$1 = "Запускает регулятор {name} сейчас и при каждой загрузке. Одновременно может работать только один регулятор GPU.";
var enabled$1 = "Включён";
var error$1 = "Изменение не удалось подтвердить.";
var estimated$1 = "оцененный";
var external$1 = "Топология изменена за пределами быстрого доступа.";
var fan$1 = "ФАН";
var fanBalanced$1 = "Сбалансированный";
var fanBoost$1 = "Усиленный";
var fanCause$1 = "Драйвер NCT, маршрут hwmon, канал PWM или обратная запись недоступны.";
var fanGuidance$1 = "Верните канал в автоматический режим и повторите попытку.";
var fanOperationFailed$1 = "Сбой в работе вентилятора.";
var fanPresets$1 = "Пресеты";
var fanPresetsHint$1 = "Каждый пресет задаёт все активные системные вентиляторы вместе, но никогда PWM2 или разъём, отмеченный как помпа. Скорости начинаются с 20 %.";
var fanQuiet$1 = "Тихий";
var fanRpmObserved$1 = "RPMнаблюдал";
var fanUnverified$1 = "проводка не проверена";
var fanWiring$1 = "PWM 2 — канал по умолчанию; проверьте проводку насоса/вентилятора перед применением ручной скорости.";
var fans$1 = "Вентиляторы";
var gameCpuNote$1 = "CPU сохраняет текущую настройку: её разгон считается надёжным только после стресс-теста, который нельзя запускать при каждом старте игры.";
var gameNoProfile$1 = "Без профиля: используются текущие настройки";
var gameNotRunning$1 = "Запустите игру, чтобы назначить ей свой профиль GPU и вентиляторов.";
var gameProfileActive$1 = "АКТИВЕН";
var gameProfileApplied$1 = "Профиль игры применён";
var gameProfileNotApplied$1 = "Профиль игры не применён";
var gameProfileRestored$1 = "Прежние настройки восстановлены";
var gameProfileSave$1 = "Сохранить для этой игры";
var gamesEmpty$1 = "Сохранённых игр пока нет.";
var gddr6Unavailable$1 = "Не обнаружено · сначала примените патч SMU в режиме рабочего стола.";
var governor$1 = "Governor";
var governorConflict$1 = "Cyan и Oberon активны. Остановите один в режиме рабочего стола.";
var governorMissing$1 = "Включите Cyan или Oberon в режиме рабочего стола.";
var governorService$1 = "Служба регулятора";
var gpuAction$1 = "Обновите статус GPU и проверьте активный регулятор в режиме рабочего стола.";
var gpuBusyCause$1 = "GPU не находится в состоянии ожидания, необходимом для этого изменения Oberon.";
var gpuBusyGuidance$1 = "Подождите, пока GPU вернется к частоте 1000 МГц, затем повторите попытку.";
var gpuCause$1 = "Активный регулятор или рабочее состояние оборудования не подтвердили запрошенное изменение.";
var gpuDbusAction$1 = "В режиме рабочего стола оставьте один регулятор активным и подождите, пока D-Bus не отобразится «Подключено».";
var gpuDbusCause$1 = "Cyan остановлен, все еще запускается, неправильно настроен или конфликтует с Oberon.";
var gpuDbusFailed$1 = "Элементы управления регулятором GPU не готовы.";
var gpuLive$1 = "Живой GPU";
var gpuOperationFailed$1 = "Не удалось выполнить операцию GPU.";
var gpuRangeAction$1 = "Обновите и выберите один из профилей GPU или безопасных точек, отображаемых в данный момент.";
var gpuRangeCause$1 = "Запрошенная точка находится за пределами безопасной таблицы, о которой сообщает активный регулятор.";
var gpuRangeFailed$1 = "Выбранный диапазон GPU сейчас не поддерживается.";
var gpuVoltage$1 = "Напряжение";
var helperAction$1 = "Переустановите BC250 Центр управления из режима рабочего стола и восстановите быстрый доступ.";
var helperCause$1 = "Помощник отсутствует, имеет неправильный root-владелец или может быть изменен другим пользователем.";
var helperFailed$1 = "Защищенный помощник BC250 отсутствует или небезопасен.";
var hide$1 = "Скрыть детали";
var highFrequencyCyanOnly$1 = "Доступно только при активном governor Cyan.";
var highFrequencyPoints$1 = "TOML-точки выше 2000 МГц";
var highFrequencyPointsHint$1 = "Экспериментально. Стабильность не гарантируется, возможен сбой экрана или системы. Это редактирует только файл TOML и не меняет активный диапазон GPU.";
var unlockFrequencies$1 = "Разблокировать частоты";
var inputVoltage$1 = "Вход";
var install$1 = "Установить службу";
var installExactProfile$1 = "Будет установлен только тот профиль, который был применен и проверен во время этой загрузки.";
var keep$1 = "Держите цель";
var layoutGrid$1 = "Сетка";
var layoutList$1 = "Список";
var likelyCause$1 = "Вероятная причина";
var liveRoutingUnchanged$1 = "Живая маршрутизация не изменится.";
var loadingCpu$1 = "Чтение помощника CPU и телеметрии…";
var loadingGpu$1 = "Чтение состояния GPU…";
var loadingTopology$1 = "Чтение топологии WGP…";
var manualApplyWarning$1 = "Проверяется нагрузкой, как на рабочем столе: шаги по 100 МГц до найденной частоты с этой шкалой (около 1–2 мин). Если шаг не пройден, восстанавливается найденный профиль. Следите за температурой перед установкой службы.";
var memory$1 = "ПАМЯТЬ";
var memoryAndVideo$1 = "Память и видео";
var mode$1 = "Режим";
var monitoring$1 = "Мониторинг";
var more$1 = "Больше частот";
var next$1 = "Следующий шаг";
var no$1 = "Нет";
var oberonBusy$1 = "Подождите, пока GPU вернется к частоте 1000 МГц.";
var oberonIdle$1 = "Изменения только на холостом ходу";
var oberonReady$1 = "Готов измениться";
var operationInProgress$1 = "Выполняется операция; состояние GPU/CU возобновится после её завершения.";
var pending$1 = "в ожидании";
var perGameProfiles$1 = "Профили для игр";
var persistent$1 = "Постоянно";
var personalization$1 = "Персонализация";
var power$1 = "ПИТАНИЕ";
var profileBalanced$1 = "Баланс";
var profileBenchmark$1 = "Бенчмарк";
var profileGaming$1 = "Игровой";
var profileRecovery$1 = "Восстановление";
var protocolAction$1 = "Восстановите быстрый доступ в режиме рабочего стола, затем перезапустите загрузчик Decky.";
var protocolCause$1 = "Была обновлена только часть Центра управления BC250, или Decky сохранил работу старого процесса плагина.";
var protocolFailed$1 = "Быстрый доступ и его помощник — это разные версии.";
var ramTotal$1 = "Всего ОЗУ";
var ramUsed$1 = "Использовано ОЗУ";
var readOnly$1 = "только чтение";
var refreshInterval$1 = "Интервал обновления";
var refreshIntervalHint$1 = "Определяет, как часто обновляются вкладка мониторинга и датчики GDDR6. Не влияет на скорость применения изменений.";
var remove$1 = "Удалить службу";
var removeGame$1 = "Удалить";
var restore$1 = "Восстановить живое состояние";
var retryGuidance$1 = "Подождите несколько секунд и повторите попытку.";
var runAutomaticFirst$1 = "Сначала запустите автоматическое масштабирование";
var safeCuMinimum$1 = "Быстрый доступ обеспечивает безопасный минимум 24 CU.";
var safeRange$1 = "проверенный диапазон";
var save$1 = "Сохранить выбор";
var savedGames$1 = "Сохранённые игры";
var sensorLayout$1 = "Вид датчиков";
var serviceNotInstalled$1 = "Служба регулятора не установлена. Подготовьте её в режиме рабочего стола.";
var serviceRemovedBootProfile$1 = "Услуга удалена; обнаруженный профиль остается доступным во время этой загрузки.";
var serviceRunningBoot$1 = "Работает · запускается при загрузке";
var serviceRunningNoBoot$1 = "Работает · не включена при загрузке";
var serviceStopped$1 = "Остановлена · отключена при загрузке";
var serviceStoppedBoot$1 = "Остановлена · включена при загрузке";
var settingsTab$1 = "Настройки";
var snapshotWarning$1 = "Не удалось обновить общий снимок CU. Обновите перед внесением еще одного изменения CU.";
var speed$1 = "PWM скорость";
var stale$1 = "Данные устарели";
var storage$1 = "ХРАНИЛИЩЕ";
var storageTotal$1 = "Всего";
var storageUsed$1 = "Использовано";
var stressMissing$1 = "Зависимость от напряжения, требуемая bc250-detect, отсутствует.";
var success$1 = "Изменение подтверждено";
var swapTotal$1 = "Всего подкачки";
var swapUsed$1 = "Использовано подкачки";
var target$1 = "CU цель";
var timeoutAction$1 = "Прежде чем повторить попытку, проверьте режим рабочего стола на наличие ошибок запущенного процесса или службы.";
var timeoutCause$1 = "Помощник, служба, аппаратное средство обратного считывания или внешний набор инструментов перестали отвечать.";
var timeoutFailed$1 = "Операция превысила безопасный лимит времени.";
var topologyUnavailable$1 = "Топология WGP недоступна.";
var totalPower$1 = "Общая мощность";
var ttmLimit$1 = "Ограничение TTM";
var unavailable$1 = "недоступен";
var unchanged$1 = "Без изменений";
var unknownCause$1 = "Быстрый доступ получил ошибку, которая еще не соответствует известному компоненту.";
var usage$1 = "Загрузка";
var voltageApplyPoints$1 = "Применить точки";
var voltageConfirm$1 = "Губернатор Cyan перезапустится, чтобы прочитать новую кривую, затем текущий диапазон частот будет восстановлен. Проверьте стабильность, прежде чем полагаться на неё.";
var voltageCustom$1 = "Своя";
var voltageDiscard$1 = "Отменить";
var voltageGovernor$1 = "Governor";
var voltageHint$1 = "Повышает напряжение только для точек от 2000 МГц. Ниже можно менять одну точку шагом 5 мВ; значение губернатора — нижняя граница.";
var voltageLab$1 = "Лаборатория напряжения";
var voltageNeedsCyan$1 = "Запустите губернатор Cyan, чтобы изменить кривую напряжения.";
var vramApply$1 = "Применить VRAM";
var vramApplyDescription$1 = "Записывает объём VRAM напрямую в CMOS. Тактовая частота и тайминги памяти не изменяются.";
var vramCurrentSize$1 = "Текущий размер";
var vramPartition$1 = "РАЗДЕЛ VRAM";
var vramPending$1 = "Изменение ожидает";
var vramRebootRequired$1 = "Применяется после следующей перезагрузки.";
var vramUnavailable$1 = "Разбиение VRAM недоступно на этой системе.";
var vrmUnavailable$1 = "Не обнаружено · см. руководство по датчику питания.";
var yes$1 = "Да";
var serviceStarting$1 = "Запуск или сбой запуска · повтор";
var governorStopped$1 = "Служба governor не запущена. Используйте «Включить службу» ниже.";
var governorUnresponsive$1 = "Cyan не отвечает (чтение загрузки \"process\" блокирует его при запущенной игре). Управление диапазоном не сработает, пока он не ответит; переключите чтение загрузки на busy-flag.";
var compatStaged$1 = "Cyan не запущен: изменение сохраняется, и Cyan перезапускается с ним (если включён) или применит его при следующем запуске.";
var cpuPresetBoardAverage$1 = "Средняя плата";
var cpuPresetMidPoint$1 = "Середина";
var cpuPresetSafeMaximum$1 = "Безопасный максимум";
var cuKernelManaged$1 = "Ядро BC-250 управляет вычислительными блоками (bc250_cc_write_mode=3) и разблокировало их все при загрузке. Эта вкладка только для чтения; отключите разблокировку CU ядром в режиме рабочего стола, чтобы изменить маршрутизацию.";
var cpuMonitorApplying$1 = "Подождите: разгон CPU до {target} МГц применяется и проверяется нагрузкой. Следите за температурами.";
var cpuCoreLabel$1 = "Ядро";
var cpuCoreLocked$1 = "Заблокировано";
var cpuCoresSummary$1 = "{active}/{total} ядер · {threads} потоков";
var cpuNow$1 = "Текущая частота";
var cpuTemperature$1 = "Температура";
var cpuOcTitle$1 = "Разгон";
var cpuEstimatedVid$1 = "Расчётный VID";
var cpuOnBoot$1 = "Применяется при загрузке";
var cpuModeBoot$1 = "Служба загрузки";
var cpuThermalLimit$1 = "Тепловой предел";
var gpuDetails$1 = "Подробности";
var gpuActiveRange$1 = "Активный диапазон";
var gpuValidatedRange$1 = "Проверенный диапазон";
var gpuMemoryClock$1 = "Частота памяти";
var gpuSocClock$1 = "Частота SoC";
var gpuFabricClock$1 = "Частота fabric";
var gddr6Monitoring$1 = "Мониторинг GDDR6";
var gddr6MonitoringHint$1 = "Читает через SMU температуру каждого чипа памяти, пока включён, не дольше 10 минут; затем выключается сам, как в приложении для рабочего стола. SMU делят governor GPU и разгон CPU.";
var gddr6Off$1 = "Мониторинг выключен";
var gddr6LiveButton$1 = "Мониторинг в реальном времени";
var gddr6LiveLeft$1 = "В реальном времени · осталось {minutes} мин";
var gddr6PatchButton$1 = "Применить патч GDDR6 (эта загрузка)";
var gddr6PatchTitle$1 = "Применить патч температуры GDDR6?";
var gddr6PatchConfirm$1 = "Записывает в SMU проверенный патч bc250-memory-temperature, чтобы до следующей перезагрузки можно было читать температуры памяти. Он получен обратной разработкой и, по словам автора, не полностью проверен: неверное состояние может нарушить работу GDDR6 и вызвать нестабильность или зависание. Только для прошивки P3.0; ждёт, если governor GPU запускается.";
var gddr6PatchOk$1 = "Применить патч";
var gddr6PatchInactive$1 = "Патч GDDR6 не применён в этой загрузке.";
var gddr6Patching$1 = "Применяется патч GDDR6…";
var memoryMonitoring$1 = "Мониторинг памяти";
var ttmTitle$1 = "ЛИМИТ ПАМЯТИ GPU";
var ttmHelp$1 = "Сколько системной памяти GPU может использовать сверх VRAM (GTT). Игры, которым не хватает VRAM, используют её.";
var ttmNow$1 = "GTT сейчас";
var ttmNextBoot$1 = "Следующая загрузка";
var ttmKernelDefault$1 = "По умолчанию ядра";
var ttmSetElsewhereShort$1 = "задано извне";
var ttmSetElsewhere$1 = "Этот лимит задан вне Control Center и остаётся без изменений.";
var ttmReading$1 = "Чтение лимита памяти GPU…";
var ttmUnavailable$1 = "В этой системе нельзя задать лимит памяти GPU.";
var ttmApply$1 = "Применить лимит";
var ttmApplyDescription$1 = "Сохраняется как параметр загрузки ядра — тот же, что использует настольное приложение. В Bazzite rpm-ostree создаёт новое развёртывание, это может занять минуту.";
var ttmGttOverride$1 = "Задан amdgpu.gttsize={value}, он перекрывает этот лимит; сначала удалите его.";
var ttmLegacy$1 = "Старая версия Control Center заново задаёт лимит при каждой загрузке; примените или сбросьте его один раз, чтобы перенести в параметр загрузки.";
var ttmVramPending$1 = "Ожидает новый размер VRAM: после следующей загрузки останется {size} системной памяти, поэтому большие лимиты не предлагаются.";
var vramTtmConflict$1 = "Лимит памяти GPU для следующей загрузки ({limit}) больше, чем {size} системной памяти, которые оставляет этот размер VRAM. Затем уменьшите лимит.";
var ttmFailed$1 = "Не удалось изменить лимит памяти GPU.";
var ttmCause$1 = "Эта система не может сохранить параметр загрузки, лимит уже задан другим инструментом, или загрузчик либо rpm-ostree отклонили изменение.";
var ttmAction$1 = "Прочитайте причину в разделе «Лимит памяти GPU» и повторите, когда загрузчик или rpm-ostree освободятся.";
var gpuResets$1 = "Сбросы GPU";
var gpuResetsNone$1 = "Нет с момента загрузки";
var gpuResetsHint$1 = "Журнал ядра показывает, что GPU зависал с момента загрузки. Подробности — в разделе GPU › Подробности.";
var privilegeFailed$1 = "Быстрый доступ запущен без прав root.";
var privilegeAction$1 = "Перезапустите Decky Loader; если ошибка повторится, переустановите быстрый доступ из режима рабочего стола.";
var contextFailed$1 = "Эта система не может запустить быстрый доступ.";
var contextAction$1 = "На этой системе используйте BC250 Центр управления в режиме рабочего стола.";
var hardwareFailed$1 = "Оборудование BC-250 не обнаружено.";
var hardwareAction$1 = "Перезагрузитесь с ядром BC250 и проверьте, что GPU (1002:13fe) есть в списке.";
var requestFailed$1 = "Панель запросила значение, которое не предлагается.";
var requestAction$1 = "Закройте и снова откройте быстрый доступ, затем выберите одно из показанных значений.";
var internalFailed$1 = "Помощник неожиданно остановился.";
var internalAction$1 = "Повторите попытку один раз; если ошибка повторится, скопируйте подробности для поддержки.";
var backendFailed$1 = "Бэкенд плагина столкнулся с неожиданной ошибкой.";
var noResponseFailed$1 = "Бэкенд плагина не ответил.";
var noResponseAction$1 = "Закройте и снова откройте быстрый доступ; если ошибка повторится, перезапустите Decky Loader.";
var gpuServiceFailed$1 = "Служба регулятора GPU не изменилась.";
var gpuServiceAction$1 = "В режиме рабочего стола оставьте включённым только один регулятор и проверьте состояние его службы.";
var gpuConflictFailed$1 = "Cyan и Oberon активны одновременно.";
var gpuVerifyFailed$1 = "GPU не подтвердил изменение.";
var gpuVoltageFailed$1 = "Кривая напряжения GPU не изменена.";
var gpuBusyFailed$1 = "GPU не находится в простое.";
var cuKernelFailed$1 = "Вычислительными блоками управляет ядро.";
var cuKernelAction$1 = "Отключите разблокировку CU в ядре в режиме рабочего стола, чтобы менять маршрутизацию здесь.";
var fanExternalFailed$1 = "Вентилятор передан другой программе.";
var fanExternalAction$1 = "Сначала верните управление на странице «Вентиляторы» в режиме рабочего стола.";
var cpuServiceFailed$1 = "Служба загрузки CPU не изменилась.";
var cpuServiceAction$1 = "Устанавливайте её только после того, как точный профиль прошёл живой тест в этой загрузке.";
var vramFailed$1 = "Не удалось изменить размер VRAM.";
var vramAction$1 = "Выберите один из предложенных размеров; если ошибка повторится, примените его из режима рабочего стола.";
var gddr6Failed$1 = "Патч температуры GDDR6 не применён.";
var gddr6Action$1 = "Нужны прошивка P3.0 и регулятор GPU, который уже полностью запустился.";
var gameProfilesFailed$1 = "Профиль для игры не сохранён.";
var gameProfilesAction$1 = "Удалите игру, в которую больше не играете, и сохраните снова.";
var desktopCode$1 = "Код рабочего стола";
var exitStatus$1 = "Код выхода";
var copyDetails$1 = "Копировать подробности";
var copied$1 = "Подробности скопированы";
var copyFailed$1 = "Копирование здесь недоступно";
var pythonAction$1 = "Помощнику нужен Python 3.11 или новее; обновите систему и переустановите из режима рабочего стола.";
var fanModeFirmware$1 = "BIOS";
var fanModeFixed$1 = "Фиксированная";
var fanModeCurve$1 = "Кривая";
var fanModeMix$1 = "Смесь";
var fanPump$1 = "Помпа";
var fanStopped$1 = "Вентилятор остановлен";
var fanServiceDrives$1 = "Этим разъёмом управляет служба вентиляторов рабочего стола. Скорость, заданная здесь, приостанавливает её до возобновления.";
var fanPumpFloor$1 = "Этот разъём питает помпу: она никогда не работает ниже 30 %.";
var fanResume$1 = "Возобновить службу вентиляторов";
var sleepTab$1 = "Сон";
var sleepTitle$1 = "ВСТРОЕННЫЙ РЕЖИМ СНА";
var sleepStatus$1 = "ГОТОВНОСТЬ ПОСЛЕ ЗАГРУЗКИ";
var sleepMode$1 = "РЕЖИМ КНОПКИ СНА";
var sleepPowerOff$1 = "ПОВЕДЕНИЕ ПРИ ВЫКЛЮЧЕНИИ";
var sleepHibernateDisk$1 = "ВЫКЛЮЧЕНИЕ ПОСЛЕ ГИБЕРНАЦИИ S4";
var sleepActions$1 = "БЫСТРЫЕ ДЕЙСТВИЯ";
var sleepNotInstalled$1 = "bc250-native-sleep не установлен";
var sleepInstallHint$1 = "Установите его через BC250 Control Center → Дополнительные настройки → Совместимость → Система.";
var sleepLoading$1 = "Проверка bc250-native-sleep…";
var sleepModeS3$1 = "S3";
var sleepModeS4$1 = "S4";
var sleepModePause$1 = "Пауза";
var sleepDescS3$1 = "ACPI S3 (~10 Вт): переход в сон менее чем за 1 с, пробуждение примерно за 6–15 с. Игра и сеанс сохраняются.";
var sleepDescS4$1 = "Гибернация S4 (~5,5 Вт): сохраняет содержимое ОЗУ на диск и выключает систему. Все разблокированные ядра остаются доступными.";
var sleepDescPause$1 = "Быстрая пауза: приостанавливает игру (SIGSTOP), отключает звук, переводит телевизор в режим ожидания и снижает обороты вентиляторов (защита при 65 °C). Мгновенное возобновление, все ядра сохраняются.";
var sleepUnlockedWarn$1 = "При разблокированных 8 ядрах после пробуждения из S3 до перезагрузки доступны только 6. Чтобы сохранить все 8, используйте S4 или быструю паузу.";
var sleepShutdownDefault$1 = "Обычное";
var sleepShutdownWake$1 = "Пробуждение по USB";
var sleepShutdownDefaultDesc$1 = "Обычное выключение S5 с отключённым пробуждением по GPE, чтобы избежать самопроизвольного включения.";
var sleepShutdownWakeDesc$1 = "Использует S4 с zram (~5 Вт). Плату можно включить проводным геймпадом или через приёмник 2,4 ГГц в синем порту USB 3.0.";
var sleepDiskPlatform$1 = "Платформа";
var sleepDiskShutdown$1 = "Выключение";
var sleepDiskDesc$1 = "Выберите «Выключение», если в режиме «Платформа» (ACPI) после гибернации продолжают работать вентиляторы или светодиоды.";
var sleepNow$1 = "Перейти в сон";
var sleepHibernateNow$1 = "Гибернация (S4)";
var sleepPauseNow$1 = "Быстрая пауза";
var sleepResumeNow$1 = "Снять с паузы";
var sleepReady$1 = "Готово";
var sleepOff$1 = "Выключено";
var sleepThreads$1 = "Потоки ЦП";
var sleepModule$1 = "Модуль bc250_pm";
var ru = {
	sleepDiskStorage: sleepDiskStorage$1,
	sleepEightCores: sleepEightCores$1,
	sleepInstant: sleepInstant$1,
	sleepHibernateStatus: sleepHibernateStatus$1,
	waitingForSample: waitingForSample$1,
	accentBlue: accentBlue$1,
	accentColor: accentColor$1,
	accentCyan: accentCyan$1,
	accentGreen: accentGreen$1,
	accentOrange: accentOrange$1,
	accentPurple: accentPurple$1,
	accentWhite: accentWhite$1,
	aceHint: aceHint$1,
	aceInUse: aceInUse$1,
	aceMeasuring: aceMeasuring$1,
	advanced: advanced$1,
	allSensors: allSensors$1,
	apply: apply$1,
	applyAutomatically: applyAutomatically$1,
	applyChanges: applyChanges$1,
	assignProfile: assignProfile$1,
	automatic: automatic$1,
	automaticApplyWarning: automaticApplyWarning$1,
	board: board$1,
	boardSetup: boardSetup$1,
	busyAction: busyAction$1,
	busyCause: busyCause$1,
	busyFailed: busyFailed$1,
	cancel: cancel$1,
	channel: channel$1,
	close: close$1,
	compatApply: compatApply$1,
	compatConfirm: compatConfirm$1,
	compatFixFrequency: compatFixFrequency$1,
	compatFixMetrics: compatFixMetrics$1,
	compatHint: compatHint$1,
	compatNeedsCyan: compatNeedsCyan$1,
	compatProcessWarning: compatProcessWarning$1,
	compatSetMethod: compatSetMethod$1,
	compatTitle: compatTitle$1,
	compatTemperature: compatTemperature$1,
	compatUsage: compatUsage$1,
	compute: compute$1,
	controller: controller$1,
	cpuApplyAuto: cpuApplyAuto$1,
	cpuApplyManual: cpuApplyManual$1,
	cpuApplying: cpuApplying$1,
	cpuCause: cpuCause$1,
	cpuDetectHelp: cpuDetectHelp$1,
	cpuDetected: cpuDetected$1,
	cpuFrequency: cpuFrequency$1,
	cpuGuidance: cpuGuidance$1,
	cpuHelperUnavailable: cpuHelperUnavailable$1,
	cpuLiveClock: cpuLiveClock$1,
	cpuManual: cpuManual$1,
	cpuManualHelp: cpuManualHelp$1,
	cpuNeedsDetection: cpuNeedsDetection$1,
	cpuOperationFailed: cpuOperationFailed$1,
	cpuPleaseWait: cpuPleaseWait$1,
	cpuScale: cpuScale$1,
	cpuStatusUnavailable: cpuStatusUnavailable$1,
	cpuTarget: cpuTarget$1,
	cpuTrial: cpuTrial$1,
	cpuVerifyAction: cpuVerifyAction$1,
	cpuVerifyCause: cpuVerifyCause$1,
	cpuVerifyFailed: cpuVerifyFailed$1,
	cpuVidCeiling: cpuVidCeiling$1,
	cpuVoltage: cpuVoltage$1,
	cuBackendAction: cuBackendAction$1,
	cuBackendCause: cuBackendCause$1,
	cuBackendFailed: cuBackendFailed$1,
	cuCause: cuCause$1,
	cuGuidance: cuGuidance$1,
	cuOperationFailed: cuOperationFailed$1,
	current: current$1,
	details: details$1,
	detected: detected$1,
	diagnosticCode: diagnosticCode$1,
	disableHighPoints: disableHighPoints$1,
	disableService: disableService$1,
	disableServiceHint: disableServiceHint$1,
	disabled: disabled$1,
	editProfile: editProfile$1,
	elapsed: elapsed$1,
	enableHighPoints: enableHighPoints$1,
	enableService: enableService$1,
	enableServiceHint: enableServiceHint$1,
	enabled: enabled$1,
	error: error$1,
	estimated: estimated$1,
	external: external$1,
	fan: fan$1,
	fanBalanced: fanBalanced$1,
	fanBoost: fanBoost$1,
	fanCause: fanCause$1,
	fanGuidance: fanGuidance$1,
	fanOperationFailed: fanOperationFailed$1,
	fanPresets: fanPresets$1,
	fanPresetsHint: fanPresetsHint$1,
	fanQuiet: fanQuiet$1,
	fanRpmObserved: fanRpmObserved$1,
	fanUnverified: fanUnverified$1,
	fanWiring: fanWiring$1,
	fans: fans$1,
	gameCpuNote: gameCpuNote$1,
	gameNoProfile: gameNoProfile$1,
	gameNotRunning: gameNotRunning$1,
	gameProfileActive: gameProfileActive$1,
	gameProfileApplied: gameProfileApplied$1,
	gameProfileNotApplied: gameProfileNotApplied$1,
	gameProfileRestored: gameProfileRestored$1,
	gameProfileSave: gameProfileSave$1,
	gamesEmpty: gamesEmpty$1,
	gddr6Unavailable: gddr6Unavailable$1,
	governor: governor$1,
	governorConflict: governorConflict$1,
	governorMissing: governorMissing$1,
	governorService: governorService$1,
	gpuAction: gpuAction$1,
	gpuBusyCause: gpuBusyCause$1,
	gpuBusyGuidance: gpuBusyGuidance$1,
	gpuCause: gpuCause$1,
	gpuDbusAction: gpuDbusAction$1,
	gpuDbusCause: gpuDbusCause$1,
	gpuDbusFailed: gpuDbusFailed$1,
	gpuLive: gpuLive$1,
	gpuOperationFailed: gpuOperationFailed$1,
	gpuRangeAction: gpuRangeAction$1,
	gpuRangeCause: gpuRangeCause$1,
	gpuRangeFailed: gpuRangeFailed$1,
	gpuVoltage: gpuVoltage$1,
	helperAction: helperAction$1,
	helperCause: helperCause$1,
	helperFailed: helperFailed$1,
	hide: hide$1,
	highFrequencyCyanOnly: highFrequencyCyanOnly$1,
	highFrequencyPoints: highFrequencyPoints$1,
	highFrequencyPointsHint: highFrequencyPointsHint$1,
	unlockFrequencies: unlockFrequencies$1,
	inputVoltage: inputVoltage$1,
	install: install$1,
	installExactProfile: installExactProfile$1,
	keep: keep$1,
	layoutGrid: layoutGrid$1,
	layoutList: layoutList$1,
	likelyCause: likelyCause$1,
	liveRoutingUnchanged: liveRoutingUnchanged$1,
	loadingCpu: loadingCpu$1,
	loadingGpu: loadingGpu$1,
	loadingTopology: loadingTopology$1,
	manualApplyWarning: manualApplyWarning$1,
	memory: memory$1,
	memoryAndVideo: memoryAndVideo$1,
	mode: mode$1,
	monitoring: monitoring$1,
	more: more$1,
	next: next$1,
	no: no$1,
	oberonBusy: oberonBusy$1,
	oberonIdle: oberonIdle$1,
	oberonReady: oberonReady$1,
	operationInProgress: operationInProgress$1,
	pending: pending$1,
	perGameProfiles: perGameProfiles$1,
	persistent: persistent$1,
	personalization: personalization$1,
	power: power$1,
	profileBalanced: profileBalanced$1,
	profileBenchmark: profileBenchmark$1,
	profileGaming: profileGaming$1,
	profileRecovery: profileRecovery$1,
	protocolAction: protocolAction$1,
	protocolCause: protocolCause$1,
	protocolFailed: protocolFailed$1,
	ramTotal: ramTotal$1,
	ramUsed: ramUsed$1,
	readOnly: readOnly$1,
	refreshInterval: refreshInterval$1,
	refreshIntervalHint: refreshIntervalHint$1,
	remove: remove$1,
	removeGame: removeGame$1,
	restore: restore$1,
	retryGuidance: retryGuidance$1,
	runAutomaticFirst: runAutomaticFirst$1,
	safeCuMinimum: safeCuMinimum$1,
	safeRange: safeRange$1,
	save: save$1,
	savedGames: savedGames$1,
	sensorLayout: sensorLayout$1,
	serviceNotInstalled: serviceNotInstalled$1,
	serviceRemovedBootProfile: serviceRemovedBootProfile$1,
	serviceRunningBoot: serviceRunningBoot$1,
	serviceRunningNoBoot: serviceRunningNoBoot$1,
	serviceStopped: serviceStopped$1,
	serviceStoppedBoot: serviceStoppedBoot$1,
	settingsTab: settingsTab$1,
	snapshotWarning: snapshotWarning$1,
	speed: speed$1,
	stale: stale$1,
	storage: storage$1,
	storageTotal: storageTotal$1,
	storageUsed: storageUsed$1,
	stressMissing: stressMissing$1,
	success: success$1,
	swapTotal: swapTotal$1,
	swapUsed: swapUsed$1,
	target: target$1,
	timeoutAction: timeoutAction$1,
	timeoutCause: timeoutCause$1,
	timeoutFailed: timeoutFailed$1,
	topologyUnavailable: topologyUnavailable$1,
	totalPower: totalPower$1,
	ttmLimit: ttmLimit$1,
	unavailable: unavailable$1,
	unchanged: unchanged$1,
	unknownCause: unknownCause$1,
	usage: usage$1,
	voltageApplyPoints: voltageApplyPoints$1,
	voltageConfirm: voltageConfirm$1,
	voltageCustom: voltageCustom$1,
	voltageDiscard: voltageDiscard$1,
	voltageGovernor: voltageGovernor$1,
	voltageHint: voltageHint$1,
	voltageLab: voltageLab$1,
	voltageNeedsCyan: voltageNeedsCyan$1,
	vramApply: vramApply$1,
	vramApplyDescription: vramApplyDescription$1,
	vramCurrentSize: vramCurrentSize$1,
	vramPartition: vramPartition$1,
	vramPending: vramPending$1,
	vramRebootRequired: vramRebootRequired$1,
	vramUnavailable: vramUnavailable$1,
	vrmUnavailable: vrmUnavailable$1,
	yes: yes$1,
	serviceStarting: serviceStarting$1,
	governorStopped: governorStopped$1,
	governorUnresponsive: governorUnresponsive$1,
	compatStaged: compatStaged$1,
	cpuPresetBoardAverage: cpuPresetBoardAverage$1,
	cpuPresetMidPoint: cpuPresetMidPoint$1,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$1,
	cuKernelManaged: cuKernelManaged$1,
	cpuMonitorApplying: cpuMonitorApplying$1,
	cpuCoreLabel: cpuCoreLabel$1,
	cpuCoreLocked: cpuCoreLocked$1,
	cpuCoresSummary: cpuCoresSummary$1,
	cpuNow: cpuNow$1,
	cpuTemperature: cpuTemperature$1,
	cpuOcTitle: cpuOcTitle$1,
	cpuEstimatedVid: cpuEstimatedVid$1,
	cpuOnBoot: cpuOnBoot$1,
	cpuModeBoot: cpuModeBoot$1,
	cpuThermalLimit: cpuThermalLimit$1,
	gpuDetails: gpuDetails$1,
	gpuActiveRange: gpuActiveRange$1,
	gpuValidatedRange: gpuValidatedRange$1,
	gpuMemoryClock: gpuMemoryClock$1,
	gpuSocClock: gpuSocClock$1,
	gpuFabricClock: gpuFabricClock$1,
	gddr6Monitoring: gddr6Monitoring$1,
	gddr6MonitoringHint: gddr6MonitoringHint$1,
	gddr6Off: gddr6Off$1,
	gddr6LiveButton: gddr6LiveButton$1,
	gddr6LiveLeft: gddr6LiveLeft$1,
	gddr6PatchButton: gddr6PatchButton$1,
	gddr6PatchTitle: gddr6PatchTitle$1,
	gddr6PatchConfirm: gddr6PatchConfirm$1,
	gddr6PatchOk: gddr6PatchOk$1,
	gddr6PatchInactive: gddr6PatchInactive$1,
	gddr6Patching: gddr6Patching$1,
	memoryMonitoring: memoryMonitoring$1,
	ttmTitle: ttmTitle$1,
	ttmHelp: ttmHelp$1,
	ttmNow: ttmNow$1,
	ttmNextBoot: ttmNextBoot$1,
	ttmKernelDefault: ttmKernelDefault$1,
	ttmSetElsewhereShort: ttmSetElsewhereShort$1,
	ttmSetElsewhere: ttmSetElsewhere$1,
	ttmReading: ttmReading$1,
	ttmUnavailable: ttmUnavailable$1,
	ttmApply: ttmApply$1,
	ttmApplyDescription: ttmApplyDescription$1,
	ttmGttOverride: ttmGttOverride$1,
	ttmLegacy: ttmLegacy$1,
	ttmVramPending: ttmVramPending$1,
	vramTtmConflict: vramTtmConflict$1,
	ttmFailed: ttmFailed$1,
	ttmCause: ttmCause$1,
	ttmAction: ttmAction$1,
	gpuResets: gpuResets$1,
	gpuResetsNone: gpuResetsNone$1,
	gpuResetsHint: gpuResetsHint$1,
	privilegeFailed: privilegeFailed$1,
	privilegeAction: privilegeAction$1,
	contextFailed: contextFailed$1,
	contextAction: contextAction$1,
	hardwareFailed: hardwareFailed$1,
	hardwareAction: hardwareAction$1,
	requestFailed: requestFailed$1,
	requestAction: requestAction$1,
	internalFailed: internalFailed$1,
	internalAction: internalAction$1,
	backendFailed: backendFailed$1,
	noResponseFailed: noResponseFailed$1,
	noResponseAction: noResponseAction$1,
	gpuServiceFailed: gpuServiceFailed$1,
	gpuServiceAction: gpuServiceAction$1,
	gpuConflictFailed: gpuConflictFailed$1,
	gpuVerifyFailed: gpuVerifyFailed$1,
	gpuVoltageFailed: gpuVoltageFailed$1,
	gpuBusyFailed: gpuBusyFailed$1,
	cuKernelFailed: cuKernelFailed$1,
	cuKernelAction: cuKernelAction$1,
	fanExternalFailed: fanExternalFailed$1,
	fanExternalAction: fanExternalAction$1,
	cpuServiceFailed: cpuServiceFailed$1,
	cpuServiceAction: cpuServiceAction$1,
	vramFailed: vramFailed$1,
	vramAction: vramAction$1,
	gddr6Failed: gddr6Failed$1,
	gddr6Action: gddr6Action$1,
	gameProfilesFailed: gameProfilesFailed$1,
	gameProfilesAction: gameProfilesAction$1,
	desktopCode: desktopCode$1,
	exitStatus: exitStatus$1,
	copyDetails: copyDetails$1,
	copied: copied$1,
	copyFailed: copyFailed$1,
	pythonAction: pythonAction$1,
	fanModeFirmware: fanModeFirmware$1,
	fanModeFixed: fanModeFixed$1,
	fanModeCurve: fanModeCurve$1,
	fanModeMix: fanModeMix$1,
	fanPump: fanPump$1,
	fanStopped: fanStopped$1,
	fanServiceDrives: fanServiceDrives$1,
	fanPumpFloor: fanPumpFloor$1,
	fanResume: fanResume$1,
	sleepTab: sleepTab$1,
	sleepTitle: sleepTitle$1,
	sleepStatus: sleepStatus$1,
	sleepMode: sleepMode$1,
	sleepPowerOff: sleepPowerOff$1,
	sleepHibernateDisk: sleepHibernateDisk$1,
	sleepActions: sleepActions$1,
	sleepNotInstalled: sleepNotInstalled$1,
	sleepInstallHint: sleepInstallHint$1,
	sleepLoading: sleepLoading$1,
	sleepModeS3: sleepModeS3$1,
	sleepModeS4: sleepModeS4$1,
	sleepModePause: sleepModePause$1,
	sleepDescS3: sleepDescS3$1,
	sleepDescS4: sleepDescS4$1,
	sleepDescPause: sleepDescPause$1,
	sleepUnlockedWarn: sleepUnlockedWarn$1,
	sleepShutdownDefault: sleepShutdownDefault$1,
	sleepShutdownWake: sleepShutdownWake$1,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$1,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$1,
	sleepDiskPlatform: sleepDiskPlatform$1,
	sleepDiskShutdown: sleepDiskShutdown$1,
	sleepDiskDesc: sleepDiskDesc$1,
	sleepNow: sleepNow$1,
	sleepHibernateNow: sleepHibernateNow$1,
	sleepPauseNow: sleepPauseNow$1,
	sleepResumeNow: sleepResumeNow$1,
	sleepReady: sleepReady$1,
	sleepOff: sleepOff$1,
	sleepThreads: sleepThreads$1,
	sleepModule: sleepModule$1
};

var sleepDiskStorage = "На диск";
var sleepEightCores = "8 ядер";
var sleepInstant = "Миттєво";
var sleepHibernateStatus = "Гібернація S4";
var waitingForSample = "Очікування показань";
var accentBlue = "Синій";
var accentColor = "Колір акценту";
var accentCyan = "Блакитний";
var accentGreen = "Зелений";
var accentOrange = "Помаранчевий";
var accentPurple = "Фіолетовий";
var accentWhite = "Білий";
var aceHint = "Час на обчислювальних чергах, за даними amdgpu, з будь-яким драйвером: Mesa від MastaG (async compute увімкнено за замовчуванням) або збірка GFX1013 із застосунку. Зростає, лише коли гра справді використовує async compute.";
var aceInUse = "Async compute (ACE) використовується";
var aceMeasuring = "Вимірювання…";
var advanced = "Додатково";
var allSensors = "Усі";
var apply = "Застосувати";
var applyAutomatically = "Застосовувати під час запуску гри";
var applyChanges = "Застосувати зміни";
var assignProfile = "Призначити профіль";
var automatic = "Автоматичний";
var automaticApplyWarning = "bc250-detect перевірить CPU під навантаженням, виведе масштаб і застосує лише знайдений результат. Слідкуйте за температурою та стабільністю.";
var board = "Плата";
var boardSetup = "Налаштування плати";
var busyAction = "Дочекайтеся завершення поточної операції, оновіть і повторіть спробу.";
var busyCause = "Попереднє натискання, робочий процес на робочому столі або зовнішній набір інструментів усе ще утримують апаратне блокування.";
var busyFailed = "Інша операція BC250 все ще виконується.";
var cancel = "Скасувати";
var channel = "Канал PWM";
var close = "Відхилити";
var compatApply = "Застосувати сумісність";
var compatConfirm = "Cyan перезапуститься, щоб застосувати це. Якщо він відповідав, поточний діапазон частот буде відновлено.";
var compatFixFrequency = "Виправити частоти";
var compatFixMetrics = "Виправити метрики";
var compatHint = "Торкайтеся цього лише якщо показники вище виглядають неправильно.";
var compatNeedsCyan = "Встановіть Cyan (або зупиніть Oberon) у режимі робочого столу, щоб змінити це.";
var compatProcessWarning = "Читання process перебирає кожен відкритий файл кожної програми. Поки відкрита гра, Cyan перестає відповідати: діапазон, точки +2000 МГц і лабораторія напруги не працюють, доки гра не закриється. busy-flag — типове значення.";
var compatSetMethod = "Метод governor";
var compatTitle = "Сумісність";
var compatTemperature = "Зчитування температури";
var compatUsage = "Зчитування навантаження";
var compute = "ОБЧИСЛЮВАЛЬНІ БЛОКИ";
var controller = "Контролер";
var cpuApplyAuto = "Застосувати OC · автоматичний масштаб";
var cpuApplyManual = "Застосувати OC · ручну шкалу";
var cpuApplying = "Застосування розгону CPU";
var cpuCause = "Детектор, залежність від стресу, помічник SMU або вибраний профіль не завершилися безпечно.";
var cpuDetectHelp = "Калібрує під навантаженням і застосовує точний результат";
var cpuDetected = "Виявлена конфігурація";
var cpuFrequency = "Цільова частота";
var cpuGuidance = "Перегляньте перевірений профіль у режимі настільного комп’ютера.";
var cpuHelperUnavailable = "Захищений помічник CPU недоступний.";
var cpuLiveClock = "Жива частота";
var cpuManual = "Ручна шкала";
var cpuManualHelp = "Потрібне автоматичне виявлення на цій частоті";
var cpuNeedsDetection = "Запустіть тимчасове виявлення перед застосуванням або збереженням профілю.";
var cpuOperationFailed = "Не вдалося виконати операцію CPU.";
var cpuPleaseWait = "Будь ласка, зачекайте · тест виконується";
var cpuScale = "Шкала SMU";
var cpuStatusUnavailable = "Неможливо прочитати стан захищеного CPU.";
var cpuTarget = "Ціль";
var cpuTrial = "Детектор SMU · теплова межа";
var cpuVerifyAction = "Запустіть автоматичне визначення для цієї точної частоти в поточному завантаженні, перш ніж зберегти його.";
var cpuVerifyCause = "Доказ детектора того самого завантаження відсутній або не відповідає запитаній частоті та масштабу.";
var cpuVerifyFailed = "Не вдалося перевірити результат CPU.";
var cpuVidCeiling = "1325 мВ — це абсолютна стеля, а не рекомендована ціль. Upstream рекомендує залишатися нижче 1300 мВ.";
var cpuVoltage = "Максимальний VID";
var cuBackendAction = "Підготуйте UMR у робочому режимі, а потім знову синхронізуйте живу карту CU.";
var cuBackendCause = "UMR, його база даних GPU або живий менеджер не відповідає запущеному стеку.";
var cuBackendFailed = "Сервер Compute Units не готовий.";
var cuCause = "Запитана карта WGP і активна топологія AMDGPU не узгоджуються.";
var cuGuidance = "Оновіть і перегляньте діагностику CU, якщо вона повторюється.";
var cuOperationFailed = "Не вдалося виконати операцію CU.";
var current = "ПОТОЧНЕ";
var details = "Технічні деталі";
var detected = "контроль готовий";
var diagnosticCode = "Діагностичний код";
var disableHighPoints = "Вимкнути точки >2000 МГц";
var disableService = "Вимкнути службу";
var disableServiceHint = "Зупиняє регулятор {name} і прибирає його з автозавантаження. GPU працює на частотах драйвера, доки регулятор знову не запуститься.";
var disabled = "Вимкнено";
var editProfile = "Змінити профіль";
var elapsed = "Минув";
var enableHighPoints = "Увімкнути точки >2000 МГц";
var enableService = "Увімкнути службу";
var enableServiceHint = "Запускає регулятор {name} зараз і під час кожного завантаження. Одночасно може працювати лише один регулятор GPU.";
var enabled = "Увімкнено";
var error = "Не вдалося перевірити зміну";
var estimated = "оцінюється";
var external = "Топологія змінена за межами швидкого доступу.";
var fan = "ВЕНТИЛЯТОР";
var fanBalanced = "Збалансований";
var fanBoost = "Посилений";
var fanCause = "Драйвер NCT, маршрут hwmon, канал PWM або зворотне записування недоступні.";
var fanGuidance = "Поверніть канал до автоматичного режиму та повторіть спробу.";
var fanOperationFailed = "Помилка роботи вентилятора.";
var fanPresets = "Пресети";
var fanPresetsHint = "Кожен пресет задає всі активні системні вентилятори разом, але ніколи PWM2 чи роз'єм, позначений як помпа. Швидкості починаються з 20 %.";
var fanQuiet = "Тихий";
var fanRpmObserved = "RPMспостерігається";
var fanUnverified = "проводка неперевірена";
var fanWiring = "PWM 2 є каналом за замовчуванням; перевірте електропроводку насоса/вентилятора перед застосуванням ручної швидкості.";
var fans = "Вентилятори";
var gameCpuNote = "CPU зберігає поточне налаштування: її розгін вважається надійним лише після стрес-тесту, який не можна запускати під час кожного старту гри.";
var gameNoProfile = "Без профілю: використовуються поточні налаштування";
var gameNotRunning = "Запустіть гру, щоб призначити їй власний профіль GPU та вентиляторів.";
var gameProfileActive = "АКТИВНИЙ";
var gameProfileApplied = "Профіль гри застосовано";
var gameProfileNotApplied = "Профіль гри не застосовано";
var gameProfileRestored = "Попередні налаштування відновлено";
var gameProfileSave = "Зберегти для цієї гри";
var gamesEmpty = "Збережених ігор поки немає.";
var gddr6Unavailable = "Не виявлено · спочатку застосуйте патч SMU в режимі робочого столу.";
var governor = "Governor";
var governorConflict = "Cyan і Oberon активні. Зупиніть один у режимі робочого столу.";
var governorMissing = "Увімкніть Cyan або Oberon у режимі робочого столу.";
var governorService = "Служба регулятора";
var gpuAction = "Оновіть статус GPU та перевірте активний регулятор у режимі настільного комп’ютера.";
var gpuBusyCause = "GPU не перебуває в стані очікування, необхідному для цієї зміни Oberon.";
var gpuBusyGuidance = "Зачекайте, доки GPU повернеться до 1000 МГц, а потім повторіть спробу.";
var gpuCause = "Активний регулятор або поточний стан апаратного забезпечення не підтвердив запитану зміну.";
var gpuDbusAction = "У режимі настільного комп’ютера залиште один регулятор активним і зачекайте, доки D-Bus покаже Підключено.";
var gpuDbusCause = "Cyan зупинено, все ще запускається, неправильно налаштований або конфліктує з Oberon.";
var gpuDbusFailed = "Елементи керування GPU не готові.";
var gpuLive = "Живий GPU";
var gpuOperationFailed = "Не вдалося виконати операцію GPU.";
var gpuRangeAction = "Оновіть і виберіть один із профілів GPU або безпечних точок, які зараз відображаються.";
var gpuRangeCause = "Запитана точка знаходиться за межами безпечної таблиці, про яку повідомляє активний губернатор.";
var gpuRangeFailed = "Вибраний діапазон GPU зараз не підтримується.";
var gpuVoltage = "Напруга";
var helperAction = "Повторно встановіть BC250 Control Center із робочого режиму та відновіть Quick Access.";
var helperCause = "Помічник відсутній, має неправильне право власності або може бути змінений іншим користувачем.";
var helperFailed = "Захищений помічник BC250 відсутній або небезпечний.";
var hide = "Приховати деталі";
var highFrequencyCyanOnly = "Доступно лише коли активний governor Cyan.";
var highFrequencyPoints = "TOML-точки понад 2000 МГц";
var highFrequencyPointsHint = "Експериментально. Стабільність не гарантована, можливий збій екрана або системи. Це редагує лише файл TOML і не змінює активний діапазон GPU.";
var unlockFrequencies = "Розблокувати частоти";
var inputVoltage = "Вхід";
var install = "Установити службу";
var installExactProfile = "Буде встановлено лише точний профіль, застосований і перевірений під час цього завантаження.";
var keep = "Тримайте ціль";
var layoutGrid = "Сітка";
var layoutList = "Список";
var likelyCause = "Ймовірна причина";
var liveRoutingUnchanged = "Живий маршрут не зміниться.";
var loadingCpu = "Читання помічника CPU та телеметрії…";
var loadingGpu = "Читання стану GPU…";
var loadingTopology = "Читання топології WGP…";
var manualApplyWarning = "Перевіряється навантаженням, як на робочому столі: кроки по 100 МГц до знайденої частоти з цією шкалою (близько 1–2 хв). Якщо крок не пройдено, відновлюється знайдений профіль. Стежте за температурою перед встановленням служби.";
var memory = "ПАМ'ЯТЬ";
var memoryAndVideo = "Пам'ять і відео";
var mode = "Режим";
var monitoring = "Моніторинг";
var more = "Більше частот";
var next = "Наступний крок";
var no = "Ні";
var oberonBusy = "Зачекайте, поки GPU повернеться до 1000 МГц";
var oberonIdle = "Зміни тільки в режимі холостого ходу";
var oberonReady = "Готовий до змін";
var operationInProgress = "Виконується операція; стан GPU/CU відновиться після завершення.";
var pending = "в очікуванні";
var perGameProfiles = "Профілі для ігор";
var persistent = "Постійно";
var personalization = "Персоналізація";
var power = "ЖИВЛЕННЯ";
var profileBalanced = "Баланс";
var profileBenchmark = "Бенчмарк";
var profileGaming = "Ігровий";
var profileRecovery = "Відновлення";
var protocolAction = "Відновіть швидкий доступ у режимі робочого столу, а потім перезапустіть Decky Loader.";
var protocolCause = "Лише частина BC250 Control Center була оновлена, або Decky продовжував працювати старіший процес плагіна.";
var protocolFailed = "Швидкий доступ і його помічник є різними версіями.";
var ramTotal = "Всього ОЗП";
var ramUsed = "Використано ОЗП";
var readOnly = "лише читання";
var refreshInterval = "Інтервал оновлення";
var refreshIntervalHint = "Визначає, як часто оновлюються вкладка моніторингу та датчики GDDR6. Не впливає на швидкість застосування змін.";
var remove = "Видалити службу";
var removeGame = "Видалити";
var restore = "Відновити поточний стан";
var retryGuidance = "Зачекайте кілька секунд і повторіть спробу.";
var runAutomaticFirst = "Спочатку запустіть автоматичне масштабування";
var safeCuMinimum = "Швидкий доступ зберігає мінімум 24 CU.";
var safeRange = "перевірений діапазон";
var save = "Зберегти вибір";
var savedGames = "Збережені ігри";
var sensorLayout = "Вигляд датчиків";
var serviceNotInstalled = "Службу регулятора не встановлено. Підготуйте її в режимі робочого столу.";
var serviceRemovedBootProfile = "Сервіс видалено; виявлений профіль залишається доступним під час цього завантаження.";
var serviceRunningBoot = "Працює · запускається під час завантаження";
var serviceRunningNoBoot = "Працює · не ввімкнена під час завантаження";
var serviceStopped = "Зупинена · вимкнена під час завантаження";
var serviceStoppedBoot = "Зупинена · ввімкнена під час завантаження";
var settingsTab = "Налаштування";
var snapshotWarning = "Не вдалося оновити спільний знімок CU. Оновіть перед внесенням іншої зміни CU.";
var speed = "Швидкість PWM";
var stale = "Дані застарілі";
var storage = "СХОВИЩЕ";
var storageTotal = "Всього";
var storageUsed = "Використано";
var stressMissing = "Відсутня залежність від стресу, необхідна bc250-detect.";
var success = "Зміна перевірена";
var swapTotal = "Всього підкачки";
var swapUsed = "Використано підкачки";
var target = "Ціль CU";
var timeoutAction = "Перед повторною спробою перевірте режим робочого столу на предмет запущеного процесу чи помилки служби.";
var timeoutCause = "Помічник, служба, апаратне зчитування або зовнішній інструментарій перестали відповідати.";
var timeoutFailed = "Операція перевищила безпечний ліміт часу.";
var topologyUnavailable = "Топологія WGP недоступна.";
var totalPower = "Загальна потужність";
var ttmLimit = "Ліміт TTM";
var unavailable = "недоступний";
var unchanged = "Без змін";
var unknownCause = "Швидкий доступ отримав помилку, яка ще не відповідає відомому компоненту.";
var usage = "Завантаження";
var voltageApplyPoints = "Застосувати точки";
var voltageConfirm = "Губернатор Cyan перезапуститься, щоб прочитати нову криву, потім поточний діапазон частот буде відновлено. Перевірте стабільність, перш ніж на неї покладатися.";
var voltageCustom = "Власна";
var voltageDiscard = "Скасувати";
var voltageGovernor = "Governor";
var voltageHint = "Підвищує напругу лише для точок від 2000 МГц. Нижче можна змінювати одну точку кроком 5 мВ; значення губернатора — нижня межа.";
var voltageLab = "Лабораторія напруги";
var voltageNeedsCyan = "Запустіть губернатор Cyan, щоб змінити криву напруги.";
var vramApply = "Застосувати VRAM";
var vramApplyDescription = "Записує обсяг VRAM безпосередньо в CMOS. Тактова частота та таймінги пам'яті не змінюються.";
var vramCurrentSize = "Поточний розмір";
var vramPartition = "РОЗДІЛ VRAM";
var vramPending = "Зміна очікує";
var vramRebootRequired = "Набуває чинності після наступного перезавантаження.";
var vramUnavailable = "Розбиття VRAM недоступне в цій системі.";
var vrmUnavailable = "Не виявлено · див. посібник із датчика живлення.";
var yes = "Так";
var serviceStarting = "Запуск або збій запуску · повтор";
var governorStopped = "Служба governor не запущена. Скористайтеся «Увімкнути службу» нижче.";
var governorUnresponsive = "Cyan не відповідає (читання навантаження \"process\" блокує його під час гри). Керування діапазоном не працюватиме, доки він не відповість; перемкніть читання навантаження на busy-flag.";
var compatStaged = "Cyan не запущено: зміну буде збережено, і Cyan перезапуститься з нею (якщо увімкнено) або застосує її під час наступного запуску.";
var cpuPresetBoardAverage = "Середня плата";
var cpuPresetMidPoint = "Середина";
var cpuPresetSafeMaximum = "Безпечний максимум";
var cuKernelManaged = "Ядро BC-250 керує обчислювальними блоками (bc250_cc_write_mode=3) і розблокувало їх усі під час завантаження. Ця вкладка лише для читання; вимкніть розблокування CU ядром у режимі робочого столу, щоб змінити маршрутизацію.";
var cpuMonitorApplying = "Зачекайте: розгін CPU до {target} МГц застосовується й перевіряється навантаженням. Стежте за температурами.";
var cpuCoreLabel = "Ядро";
var cpuCoreLocked = "Заблоковано";
var cpuCoresSummary = "{active}/{total} ядер · {threads} потоків";
var cpuNow = "Поточна частота";
var cpuTemperature = "Температура";
var cpuOcTitle = "Розгін";
var cpuEstimatedVid = "Розрахунковий VID";
var cpuOnBoot = "Застосовується під час запуску";
var cpuModeBoot = "Служба запуску";
var cpuThermalLimit = "Тепловий ліміт";
var gpuDetails = "Подробиці";
var gpuActiveRange = "Активний діапазон";
var gpuValidatedRange = "Перевірений діапазон";
var gpuMemoryClock = "Частота пам'яті";
var gpuSocClock = "Частота SoC";
var gpuFabricClock = "Частота fabric";
var gddr6Monitoring = "Моніторинг GDDR6";
var gddr6MonitoringHint = "Читає через SMU температуру кожного чипа пам'яті, поки ввімкнений, не довше 10 хвилин; потім вимикається сам, як у застосунку для робочого столу. SMU ділять governor GPU і розгін CPU.";
var gddr6Off = "Моніторинг вимкнено";
var gddr6LiveButton = "Моніторинг наживо";
var gddr6LiveLeft = "Наживо · лишилося {minutes} хв";
var gddr6PatchButton = "Застосувати патч GDDR6 (цей запуск)";
var gddr6PatchTitle = "Застосувати патч температури GDDR6?";
var gddr6PatchConfirm = "Записує в SMU перевірений патч bc250-memory-temperature, щоб до наступного перезавантаження можна було читати температури пам'яті. Його отримано зворотною розробкою, і, за словами автора, він не повністю перевірений: неправильний стан може порушити роботу GDDR6 і спричинити нестабільність або зависання. Лише для прошивки P3.0; чекає, якщо governor GPU запускається.";
var gddr6PatchOk = "Застосувати патч";
var gddr6PatchInactive = "Патч GDDR6 не застосовано в цьому запуску.";
var gddr6Patching = "Застосовується патч GDDR6…";
var memoryMonitoring = "Моніторинг пам'яті";
var ttmTitle = "ЛІМІТ ПАМ'ЯТІ GPU";
var ttmHelp = "Скільки системної пам'яті GPU може використовувати понад VRAM (GTT). Ігри, яким бракує VRAM, використовують її.";
var ttmNow = "GTT зараз";
var ttmNextBoot = "Наступне завантаження";
var ttmKernelDefault = "Типово ядра";
var ttmSetElsewhereShort = "задано ззовні";
var ttmSetElsewhere = "Цей ліміт задано поза Control Center, і він лишається без змін.";
var ttmReading = "Читання ліміту пам'яті GPU…";
var ttmUnavailable = "У цій системі не можна задати ліміт пам'яті GPU.";
var ttmApply = "Застосувати ліміт";
var ttmApplyDescription = "Зберігається як параметр завантаження ядра — той самий, що використовує застосунок для робочого столу. У Bazzite rpm-ostree створює нове розгортання, це може тривати хвилину.";
var ttmGttOverride = "Задано amdgpu.gttsize={value}, він перекриває цей ліміт; спершу видаліть його.";
var ttmLegacy = "Старіша версія Control Center знову задає ліміт під час кожного завантаження; застосуйте або скиньте його один раз, щоб перенести в параметр завантаження.";
var ttmVramPending = "Очікує новий розмір VRAM: після наступного завантаження лишиться {size} системної пам'яті, тому більші ліміти не пропонуються.";
var vramTtmConflict = "Ліміт пам'яті GPU на наступне завантаження ({limit}) більший за {size} системної пам'яті, які лишає цей розмір VRAM. Потім зменште ліміт.";
var ttmFailed = "Не вдалося змінити ліміт пам'яті GPU.";
var ttmCause = "Ця система не може зберегти параметр завантаження, інший інструмент уже задав ліміт, або завантажувач чи rpm-ostree відхилили зміну.";
var ttmAction = "Прочитайте причину в розділі «Ліміт пам'яті GPU» і повторіть, коли завантажувач або rpm-ostree звільняться.";
var gpuResets = "Скидання GPU";
var gpuResetsNone = "Немає від запуску";
var gpuResetsHint = "Журнал ядра показує, що GPU зависав від запуску системи. Подробиці — у розділі GPU › Подробиці.";
var privilegeFailed = "Quick Access працює без прав root.";
var privilegeAction = "Перезапустіть Decky Loader; якщо помилка повториться, перевстановіть Quick Access із робочого режиму.";
var contextFailed = "Ця система не може запустити Quick Access.";
var contextAction = "На цій системі використовуйте BC250 Control Center у робочому режимі.";
var hardwareFailed = "Обладнання BC-250 не виявлено.";
var hardwareAction = "Перезавантажтеся з ядром BC250 і перевірте, що GPU (1002:13fe) є у списку.";
var requestFailed = "Панель запросила значення, яке не пропонується.";
var requestAction = "Закрийте й знову відкрийте Quick Access, потім виберіть одне з показаних значень.";
var internalFailed = "Помічник несподівано зупинився.";
var internalAction = "Повторіть спробу один раз; якщо помилка повториться, скопіюйте подробиці для підтримки.";
var backendFailed = "Бекенд плагіна натрапив на неочікувану помилку.";
var noResponseFailed = "Бекенд плагіна не відповів.";
var noResponseAction = "Закрийте й знову відкрийте Quick Access; якщо помилка повториться, перезапустіть Decky Loader.";
var gpuServiceFailed = "Служба регулятора GPU не змінилася.";
var gpuServiceAction = "У робочому режимі залиште ввімкненим лише один регулятор і перевірте стан його служби.";
var gpuConflictFailed = "Cyan і Oberon активні одночасно.";
var gpuVerifyFailed = "GPU не підтвердив зміну.";
var gpuVoltageFailed = "Криву напруги GPU не змінено.";
var gpuBusyFailed = "GPU не перебуває в простої.";
var cuKernelFailed = "Обчислювальними блоками керує ядро.";
var cuKernelAction = "Вимкніть розблокування CU в ядрі в робочому режимі, щоб змінювати маршрутизацію тут.";
var fanExternalFailed = "Вентилятор передано іншій програмі.";
var fanExternalAction = "Спершу поверніть керування на сторінці «Вентилятори» в робочому режимі.";
var cpuServiceFailed = "Служба завантаження CPU не змінилася.";
var cpuServiceAction = "Встановлюйте її лише після того, як точний профіль пройшов живий тест у цьому завантаженні.";
var vramFailed = "Не вдалося змінити розмір VRAM.";
var vramAction = "Виберіть один із запропонованих розмірів; якщо помилка повториться, застосуйте його з робочого режиму.";
var gddr6Failed = "Патч температури GDDR6 не застосовано.";
var gddr6Action = "Потрібні прошивка P3.0 і регулятор GPU, який уже повністю запустився.";
var gameProfilesFailed = "Профіль для гри не збережено.";
var gameProfilesAction = "Видаліть гру, у яку більше не граєте, і збережіть знову.";
var desktopCode = "Код робочого режиму";
var exitStatus = "Код виходу";
var copyDetails = "Копіювати подробиці";
var copied = "Подробиці скопійовано";
var copyFailed = "Копіювання тут недоступне";
var pythonAction = "Помічнику потрібен Python 3.11 або новіший; оновіть систему й перевстановіть із робочого режиму.";
var fanModeFirmware = "BIOS";
var fanModeFixed = "Фіксована";
var fanModeCurve = "Крива";
var fanModeMix = "Суміш";
var fanPump = "Помпа";
var fanStopped = "Вентилятор зупинено";
var fanServiceDrives = "Цим роз'ємом керує служба вентиляторів робочого столу. Швидкість, задана тут, призупиняє її до відновлення.";
var fanPumpFloor = "Цей роз'єм живить помпу: вона ніколи не працює нижче 30 %.";
var fanResume = "Відновити службу вентиляторів";
var sleepTab = "Сон";
var sleepTitle = "ВБУДОВАНИЙ РЕЖИМ СНУ";
var sleepStatus = "ГОТОВНІСТЬ ПІСЛЯ ЗАВАНТАЖЕННЯ";
var sleepMode = "РЕЖИМ КНОПКИ СНУ";
var sleepPowerOff = "ПОВЕДІНКА ПІД ЧАС ВИМКНЕННЯ";
var sleepHibernateDisk = "ВИМКНЕННЯ ПІСЛЯ ГІБЕРНАЦІЇ S4";
var sleepActions = "ШВИДКІ ДІЇ";
var sleepNotInstalled = "bc250-native-sleep не встановлено";
var sleepInstallHint = "Встановіть його через BC250 Control Center → Додаткові налаштування → Сумісність → Система.";
var sleepLoading = "Перевірка bc250-native-sleep…";
var sleepModeS3 = "S3";
var sleepModeS4 = "S4";
var sleepModePause = "Пауза";
var sleepDescS3 = "ACPI S3 (~10 Вт): перехід у сон менш ніж за 1 с, пробудження приблизно за 6–15 с. Гра й сеанс зберігаються.";
var sleepDescS4 = "Гібернація S4 (~5,5 Вт): зберігає вміст ОЗП на диск і вимикає систему. Усі розблоковані ядра залишаються доступними.";
var sleepDescPause = "Швидка пауза: призупиняє гру (SIGSTOP), вимикає звук, переводить телевізор у режим очікування та сповільнює вентилятори (захист за 65 °C). Миттєве відновлення зі збереженням усіх ядер.";
var sleepUnlockedWarn = "Коли розблоковано 8 ядер, після пробудження з S3 до перезавантаження доступні лише 6. Щоб зберегти всі 8, скористайтеся S4 або швидкою паузою.";
var sleepShutdownDefault = "Звичайне";
var sleepShutdownWake = "Пробудження через USB";
var sleepShutdownDefaultDesc = "Звичайне вимкнення S5 з вимкненим пробудженням через GPE, щоб запобігти самовільному ввімкненню.";
var sleepShutdownWakeDesc = "Використовує S4 із zram (~5 Вт). Плату можна ввімкнути дротовим геймпадом або приймачем 2,4 ГГц у синьому порту USB 3.0.";
var sleepDiskPlatform = "Платформа";
var sleepDiskShutdown = "Вимкнення";
var sleepDiskDesc = "Виберіть «Вимкнення», якщо в режимі «Платформа» (ACPI) після гібернації вентилятори або світлодіоди залишаються ввімкненими.";
var sleepNow = "Перейти в сон";
var sleepHibernateNow = "Гібернація (S4)";
var sleepPauseNow = "Швидка пауза";
var sleepResumeNow = "Відновити після паузи";
var sleepReady = "Готово";
var sleepOff = "Вимкнено";
var sleepThreads = "Потоки ЦП";
var sleepModule = "Модуль bc250_pm";
var uk = {
	sleepDiskStorage: sleepDiskStorage,
	sleepEightCores: sleepEightCores,
	sleepInstant: sleepInstant,
	sleepHibernateStatus: sleepHibernateStatus,
	waitingForSample: waitingForSample,
	accentBlue: accentBlue,
	accentColor: accentColor,
	accentCyan: accentCyan,
	accentGreen: accentGreen,
	accentOrange: accentOrange,
	accentPurple: accentPurple,
	accentWhite: accentWhite,
	aceHint: aceHint,
	aceInUse: aceInUse,
	aceMeasuring: aceMeasuring,
	advanced: advanced,
	allSensors: allSensors,
	apply: apply,
	applyAutomatically: applyAutomatically,
	applyChanges: applyChanges,
	assignProfile: assignProfile,
	automatic: automatic,
	automaticApplyWarning: automaticApplyWarning,
	board: board,
	boardSetup: boardSetup,
	busyAction: busyAction,
	busyCause: busyCause,
	busyFailed: busyFailed,
	cancel: cancel,
	channel: channel,
	close: close,
	compatApply: compatApply,
	compatConfirm: compatConfirm,
	compatFixFrequency: compatFixFrequency,
	compatFixMetrics: compatFixMetrics,
	compatHint: compatHint,
	compatNeedsCyan: compatNeedsCyan,
	compatProcessWarning: compatProcessWarning,
	compatSetMethod: compatSetMethod,
	compatTitle: compatTitle,
	compatTemperature: compatTemperature,
	compatUsage: compatUsage,
	compute: compute,
	controller: controller,
	cpuApplyAuto: cpuApplyAuto,
	cpuApplyManual: cpuApplyManual,
	cpuApplying: cpuApplying,
	cpuCause: cpuCause,
	cpuDetectHelp: cpuDetectHelp,
	cpuDetected: cpuDetected,
	cpuFrequency: cpuFrequency,
	cpuGuidance: cpuGuidance,
	cpuHelperUnavailable: cpuHelperUnavailable,
	cpuLiveClock: cpuLiveClock,
	cpuManual: cpuManual,
	cpuManualHelp: cpuManualHelp,
	cpuNeedsDetection: cpuNeedsDetection,
	cpuOperationFailed: cpuOperationFailed,
	cpuPleaseWait: cpuPleaseWait,
	cpuScale: cpuScale,
	cpuStatusUnavailable: cpuStatusUnavailable,
	cpuTarget: cpuTarget,
	cpuTrial: cpuTrial,
	cpuVerifyAction: cpuVerifyAction,
	cpuVerifyCause: cpuVerifyCause,
	cpuVerifyFailed: cpuVerifyFailed,
	cpuVidCeiling: cpuVidCeiling,
	cpuVoltage: cpuVoltage,
	cuBackendAction: cuBackendAction,
	cuBackendCause: cuBackendCause,
	cuBackendFailed: cuBackendFailed,
	cuCause: cuCause,
	cuGuidance: cuGuidance,
	cuOperationFailed: cuOperationFailed,
	current: current,
	details: details,
	detected: detected,
	diagnosticCode: diagnosticCode,
	disableHighPoints: disableHighPoints,
	disableService: disableService,
	disableServiceHint: disableServiceHint,
	disabled: disabled,
	editProfile: editProfile,
	elapsed: elapsed,
	enableHighPoints: enableHighPoints,
	enableService: enableService,
	enableServiceHint: enableServiceHint,
	enabled: enabled,
	error: error,
	estimated: estimated,
	external: external,
	fan: fan,
	fanBalanced: fanBalanced,
	fanBoost: fanBoost,
	fanCause: fanCause,
	fanGuidance: fanGuidance,
	fanOperationFailed: fanOperationFailed,
	fanPresets: fanPresets,
	fanPresetsHint: fanPresetsHint,
	fanQuiet: fanQuiet,
	fanRpmObserved: fanRpmObserved,
	fanUnverified: fanUnverified,
	fanWiring: fanWiring,
	fans: fans,
	gameCpuNote: gameCpuNote,
	gameNoProfile: gameNoProfile,
	gameNotRunning: gameNotRunning,
	gameProfileActive: gameProfileActive,
	gameProfileApplied: gameProfileApplied,
	gameProfileNotApplied: gameProfileNotApplied,
	gameProfileRestored: gameProfileRestored,
	gameProfileSave: gameProfileSave,
	gamesEmpty: gamesEmpty,
	gddr6Unavailable: gddr6Unavailable,
	governor: governor,
	governorConflict: governorConflict,
	governorMissing: governorMissing,
	governorService: governorService,
	gpuAction: gpuAction,
	gpuBusyCause: gpuBusyCause,
	gpuBusyGuidance: gpuBusyGuidance,
	gpuCause: gpuCause,
	gpuDbusAction: gpuDbusAction,
	gpuDbusCause: gpuDbusCause,
	gpuDbusFailed: gpuDbusFailed,
	gpuLive: gpuLive,
	gpuOperationFailed: gpuOperationFailed,
	gpuRangeAction: gpuRangeAction,
	gpuRangeCause: gpuRangeCause,
	gpuRangeFailed: gpuRangeFailed,
	gpuVoltage: gpuVoltage,
	helperAction: helperAction,
	helperCause: helperCause,
	helperFailed: helperFailed,
	hide: hide,
	highFrequencyCyanOnly: highFrequencyCyanOnly,
	highFrequencyPoints: highFrequencyPoints,
	highFrequencyPointsHint: highFrequencyPointsHint,
	unlockFrequencies: unlockFrequencies,
	inputVoltage: inputVoltage,
	install: install,
	installExactProfile: installExactProfile,
	keep: keep,
	layoutGrid: layoutGrid,
	layoutList: layoutList,
	likelyCause: likelyCause,
	liveRoutingUnchanged: liveRoutingUnchanged,
	loadingCpu: loadingCpu,
	loadingGpu: loadingGpu,
	loadingTopology: loadingTopology,
	manualApplyWarning: manualApplyWarning,
	memory: memory,
	memoryAndVideo: memoryAndVideo,
	mode: mode,
	monitoring: monitoring,
	more: more,
	next: next,
	no: no,
	oberonBusy: oberonBusy,
	oberonIdle: oberonIdle,
	oberonReady: oberonReady,
	operationInProgress: operationInProgress,
	pending: pending,
	perGameProfiles: perGameProfiles,
	persistent: persistent,
	personalization: personalization,
	power: power,
	profileBalanced: profileBalanced,
	profileBenchmark: profileBenchmark,
	profileGaming: profileGaming,
	profileRecovery: profileRecovery,
	protocolAction: protocolAction,
	protocolCause: protocolCause,
	protocolFailed: protocolFailed,
	ramTotal: ramTotal,
	ramUsed: ramUsed,
	readOnly: readOnly,
	refreshInterval: refreshInterval,
	refreshIntervalHint: refreshIntervalHint,
	remove: remove,
	removeGame: removeGame,
	restore: restore,
	retryGuidance: retryGuidance,
	runAutomaticFirst: runAutomaticFirst,
	safeCuMinimum: safeCuMinimum,
	safeRange: safeRange,
	save: save,
	savedGames: savedGames,
	sensorLayout: sensorLayout,
	serviceNotInstalled: serviceNotInstalled,
	serviceRemovedBootProfile: serviceRemovedBootProfile,
	serviceRunningBoot: serviceRunningBoot,
	serviceRunningNoBoot: serviceRunningNoBoot,
	serviceStopped: serviceStopped,
	serviceStoppedBoot: serviceStoppedBoot,
	settingsTab: settingsTab,
	snapshotWarning: snapshotWarning,
	speed: speed,
	stale: stale,
	storage: storage,
	storageTotal: storageTotal,
	storageUsed: storageUsed,
	stressMissing: stressMissing,
	success: success,
	swapTotal: swapTotal,
	swapUsed: swapUsed,
	target: target,
	timeoutAction: timeoutAction,
	timeoutCause: timeoutCause,
	timeoutFailed: timeoutFailed,
	topologyUnavailable: topologyUnavailable,
	totalPower: totalPower,
	ttmLimit: ttmLimit,
	unavailable: unavailable,
	unchanged: unchanged,
	unknownCause: unknownCause,
	usage: usage,
	voltageApplyPoints: voltageApplyPoints,
	voltageConfirm: voltageConfirm,
	voltageCustom: voltageCustom,
	voltageDiscard: voltageDiscard,
	voltageGovernor: voltageGovernor,
	voltageHint: voltageHint,
	voltageLab: voltageLab,
	voltageNeedsCyan: voltageNeedsCyan,
	vramApply: vramApply,
	vramApplyDescription: vramApplyDescription,
	vramCurrentSize: vramCurrentSize,
	vramPartition: vramPartition,
	vramPending: vramPending,
	vramRebootRequired: vramRebootRequired,
	vramUnavailable: vramUnavailable,
	vrmUnavailable: vrmUnavailable,
	yes: yes,
	serviceStarting: serviceStarting,
	governorStopped: governorStopped,
	governorUnresponsive: governorUnresponsive,
	compatStaged: compatStaged,
	cpuPresetBoardAverage: cpuPresetBoardAverage,
	cpuPresetMidPoint: cpuPresetMidPoint,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum,
	cuKernelManaged: cuKernelManaged,
	cpuMonitorApplying: cpuMonitorApplying,
	cpuCoreLabel: cpuCoreLabel,
	cpuCoreLocked: cpuCoreLocked,
	cpuCoresSummary: cpuCoresSummary,
	cpuNow: cpuNow,
	cpuTemperature: cpuTemperature,
	cpuOcTitle: cpuOcTitle,
	cpuEstimatedVid: cpuEstimatedVid,
	cpuOnBoot: cpuOnBoot,
	cpuModeBoot: cpuModeBoot,
	cpuThermalLimit: cpuThermalLimit,
	gpuDetails: gpuDetails,
	gpuActiveRange: gpuActiveRange,
	gpuValidatedRange: gpuValidatedRange,
	gpuMemoryClock: gpuMemoryClock,
	gpuSocClock: gpuSocClock,
	gpuFabricClock: gpuFabricClock,
	gddr6Monitoring: gddr6Monitoring,
	gddr6MonitoringHint: gddr6MonitoringHint,
	gddr6Off: gddr6Off,
	gddr6LiveButton: gddr6LiveButton,
	gddr6LiveLeft: gddr6LiveLeft,
	gddr6PatchButton: gddr6PatchButton,
	gddr6PatchTitle: gddr6PatchTitle,
	gddr6PatchConfirm: gddr6PatchConfirm,
	gddr6PatchOk: gddr6PatchOk,
	gddr6PatchInactive: gddr6PatchInactive,
	gddr6Patching: gddr6Patching,
	memoryMonitoring: memoryMonitoring,
	ttmTitle: ttmTitle,
	ttmHelp: ttmHelp,
	ttmNow: ttmNow,
	ttmNextBoot: ttmNextBoot,
	ttmKernelDefault: ttmKernelDefault,
	ttmSetElsewhereShort: ttmSetElsewhereShort,
	ttmSetElsewhere: ttmSetElsewhere,
	ttmReading: ttmReading,
	ttmUnavailable: ttmUnavailable,
	ttmApply: ttmApply,
	ttmApplyDescription: ttmApplyDescription,
	ttmGttOverride: ttmGttOverride,
	ttmLegacy: ttmLegacy,
	ttmVramPending: ttmVramPending,
	vramTtmConflict: vramTtmConflict,
	ttmFailed: ttmFailed,
	ttmCause: ttmCause,
	ttmAction: ttmAction,
	gpuResets: gpuResets,
	gpuResetsNone: gpuResetsNone,
	gpuResetsHint: gpuResetsHint,
	privilegeFailed: privilegeFailed,
	privilegeAction: privilegeAction,
	contextFailed: contextFailed,
	contextAction: contextAction,
	hardwareFailed: hardwareFailed,
	hardwareAction: hardwareAction,
	requestFailed: requestFailed,
	requestAction: requestAction,
	internalFailed: internalFailed,
	internalAction: internalAction,
	backendFailed: backendFailed,
	noResponseFailed: noResponseFailed,
	noResponseAction: noResponseAction,
	gpuServiceFailed: gpuServiceFailed,
	gpuServiceAction: gpuServiceAction,
	gpuConflictFailed: gpuConflictFailed,
	gpuVerifyFailed: gpuVerifyFailed,
	gpuVoltageFailed: gpuVoltageFailed,
	gpuBusyFailed: gpuBusyFailed,
	cuKernelFailed: cuKernelFailed,
	cuKernelAction: cuKernelAction,
	fanExternalFailed: fanExternalFailed,
	fanExternalAction: fanExternalAction,
	cpuServiceFailed: cpuServiceFailed,
	cpuServiceAction: cpuServiceAction,
	vramFailed: vramFailed,
	vramAction: vramAction,
	gddr6Failed: gddr6Failed,
	gddr6Action: gddr6Action,
	gameProfilesFailed: gameProfilesFailed,
	gameProfilesAction: gameProfilesAction,
	desktopCode: desktopCode,
	exitStatus: exitStatus,
	copyDetails: copyDetails,
	copied: copied,
	copyFailed: copyFailed,
	pythonAction: pythonAction,
	fanModeFirmware: fanModeFirmware,
	fanModeFixed: fanModeFixed,
	fanModeCurve: fanModeCurve,
	fanModeMix: fanModeMix,
	fanPump: fanPump,
	fanStopped: fanStopped,
	fanServiceDrives: fanServiceDrives,
	fanPumpFloor: fanPumpFloor,
	fanResume: fanResume,
	sleepTab: sleepTab,
	sleepTitle: sleepTitle,
	sleepStatus: sleepStatus,
	sleepMode: sleepMode,
	sleepPowerOff: sleepPowerOff,
	sleepHibernateDisk: sleepHibernateDisk,
	sleepActions: sleepActions,
	sleepNotInstalled: sleepNotInstalled,
	sleepInstallHint: sleepInstallHint,
	sleepLoading: sleepLoading,
	sleepModeS3: sleepModeS3,
	sleepModeS4: sleepModeS4,
	sleepModePause: sleepModePause,
	sleepDescS3: sleepDescS3,
	sleepDescS4: sleepDescS4,
	sleepDescPause: sleepDescPause,
	sleepUnlockedWarn: sleepUnlockedWarn,
	sleepShutdownDefault: sleepShutdownDefault,
	sleepShutdownWake: sleepShutdownWake,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc,
	sleepDiskPlatform: sleepDiskPlatform,
	sleepDiskShutdown: sleepDiskShutdown,
	sleepDiskDesc: sleepDiskDesc,
	sleepNow: sleepNow,
	sleepHibernateNow: sleepHibernateNow,
	sleepPauseNow: sleepPauseNow,
	sleepResumeNow: sleepResumeNow,
	sleepReady: sleepReady,
	sleepOff: sleepOff,
	sleepThreads: sleepThreads,
	sleepModule: sleepModule
};

const catalogs = {
    en, es, "es-419": es419, pt, ru, pl, de, uk,
};
function normalizeQuickAccessLanguage(value) {
    const raw = String(value ?? "").trim().toLowerCase().replaceAll("_", "-").split(".", 1)[0];
    const aliases = {
        english: "en", spanish: "es", latam: "es", "spanish-latam": "es",
        portuguese: "pt", brazilian: "pt", "brazilian-portuguese": "pt",
        russian: "ru", polish: "pl", german: "de", ukrainian: "uk",
    };
    const exact = aliases[raw] ?? raw;
    const supported = new Set(["en", "es", "es-419", "pt", "ru", "pl", "de", "uk"]);
    if (supported.has(exact))
        return exact;
    const base = String(exact).split("-", 1)[0];
    return base === "es" || base === "pt" || base === "ru" || base === "pl" || base === "de" || base === "uk" ? base : "en";
}
function detectedLanguage() {
    const steam = globalThis;
    const localeList = steam.LocalizationManager?.m_rgLocalesToUse;
    if (Array.isArray(localeList) && localeList.length)
        return localeList[0];
    const steamLanguage = steam.SteamClient?.Settings?.GetCurrentLanguage?.();
    if (typeof steamLanguage === "string")
        return steamLanguage;
    return globalThis.navigator?.language ?? "en";
}
const quickAccessLanguage = normalizeQuickAccessLanguage(detectedLanguage());
const text = catalogs[quickAccessLanguage];

const SENSOR_DISPLAY_GRACE_MS = 10000;
const VRM_VALUES = [
    "vrm_input_voltage_v", "vrm_total_power_w",
    "vrm_cpu_temperature_c", "vrm_cpu_voltage_v", "vrm_cpu_current_a", "vrm_cpu_power_w",
    "vrm_gpu_temperature_c", "vrm_gpu_voltage_v", "vrm_gpu_current_a", "vrm_gpu_power_w",
];
const MEMORY_VALUES = ["gddr6_chips", "gddr6_average_c", "gddr6_hotspot_c", "gddr6_hotspot_chip"];
function displaySensorSample(keys, sample) {
    return sample && performance.now() - sample.at <= SENSOR_DISPLAY_GRACE_MS
        ? sample.fields
        : Object.fromEntries(keys.map((key) => [key, undefined]));
}
function rememberSensorSample(keys, fields) {
    return { at: performance.now(), fields: Object.fromEntries(keys.map((key) => [key, fields[key]])) };
}
const getStatus = callable("status");
const getCpuTelemetry = callable("cpu_telemetry");
const getMonitorSnapshot = callable("monitor_snapshot");
const getGddr6Sensors = callable("gddr6_sensors");
const applyGddr6Patch = callable("apply_gddr6_patch");
const applyGpuProfile = callable("apply_gpu_profile");
const applyGpuSafePoint = callable("apply_gpu_safe_point");
const setGpuHighFrequencyPoints = callable("set_gpu_high_frequency_points");
const setGpuGovernorService = callable("set_gpu_governor_service");
const applyGpuVoltageLevel = callable("apply_gpu_voltage_level");
const applyGpuVoltagePoints = callable("apply_gpu_voltage_points");
const applyGpuCompatibility = callable("apply_gpu_compatibility");
const applyCuTable = callable("apply_cu_table");
const saveCuTable = callable("save_cu_table");
const installCuService = callable("install_cu_service");
const removeCuService = callable("remove_cu_service");
const applyFanChannel = callable("apply_fan_channel");
const applyCpuTuning = callable("apply_cpu_tuning");
const applyCpuScale = callable("apply_cpu_scale");
const installCpuService = callable("install_cpu_service");
const removeCpuService = callable("remove_cpu_service");
const applyVramSize = callable("apply_vram_size");
const getTtmState = callable("ttm_state");
const applyTtmLimit = callable("apply_ttm_limit");
const applySystemFanPreset = callable("apply_system_fan_preset");
const resumeFanService = callable("resume_fan_service");
const getGameProfiles = callable("game_profiles");
const saveGameProfile = callable("save_game_profile");
const removeGameProfile = callable("remove_game_profile");
const setGameProfilesEnabled = callable("set_game_profiles_enabled");
const gameStarted = callable("game_started");
const gameStopped = callable("game_stopped");
const getSleepStatus = callable("sleep_status");
const setSleepMode = callable("set_sleep_mode");
const setSleepShutdownMode = callable("set_sleep_shutdown_mode");
const setSleepHibernateMode = callable("set_sleep_hibernate_mode");
const triggerSleep = callable("trigger_sleep");
const triggerHibernate = callable("trigger_hibernate");
const triggerPause = callable("trigger_pause");
const triggerWake = callable("trigger_wake");
const fanChannels = [1, 2, 3, 4, 5];
const PUMP_FLOOR_PERCENT = 30;
// The desktop's per-channel mode and role, the same words as its Fans page.
function fanModeText(option) {
    const mode = option?.policy_mode ?? "firmware";
    const name = mode === "fixed" ? text.fanModeFixed : mode === "curve" ? text.fanModeCurve : mode === "mix" ? text.fanModeMix : text.fanModeFirmware;
    return option?.role === "pump" && mode !== "firmware" ? `${name} · ${text.fanPump}` : name;
}
function fanFault(option) {
    if (!option?.service_fault)
        return "";
    return option.service_fault === "pump-stalled" || option.service_fault === "stalled" ? text.fanStopped : option.service_fault;
}
const fanTitle = (channel, option) => option?.bios_fan ? `PWM ${channel} · BIOS ${option.bios_fan}` : `PWM ${channel}`;
const cuRows = ["SE0.SH0", "SE0.SH1", "SE1.SH0", "SE1.SH1"];
// Same ladder the desktop's own VRAM control offers; used only until the
// first status() reply carries the contract-sourced list, so the dropdown
// never renders empty on first paint.
const VRAM_PRESETS_FALLBACK = [256, 512, 1024, 3072, 4096, 5120, 6144, 7168, 8192, 12288];
function vramSizeLabel(sizeMb) {
    return sizeMb < 1024 ? `${sizeMb} MiB` : `${Math.round(sizeMb / 1024 * 10) / 10} GiB`;
}
const GIB = 1024 ** 3;
// Whole GiB of a TTM page count, the unit the choices are offered in.
function ttmGib(pages, pageSize) {
    return pages != null && pageSize > 0 ? Math.round(pages * pageSize / GIB * 10) / 10 : null;
}
const wordingFor = {
    "BC250-PROTOCOL-001": () => ({ summary: text.protocolFailed, cause: text.protocolCause, action: text.protocolAction }),
    "BC250-HELPER-001": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
    "BC250-BUSY-001": () => ({ summary: text.busyFailed, cause: text.busyCause, action: text.busyAction }),
    "BC250-TIMEOUT-001": () => ({ summary: text.timeoutFailed, cause: text.timeoutCause, action: text.timeoutAction }),
    "BC250-DBUS-001": () => ({ summary: text.gpuDbusFailed, cause: text.gpuDbusCause, action: text.gpuDbusAction }),
    "BC250-RANGE-001": () => ({ summary: text.gpuRangeFailed, cause: text.gpuRangeCause, action: text.gpuRangeAction }),
    "BC250-GPU-001": () => ({ summary: text.gpuOperationFailed, cause: text.gpuCause, action: text.gpuAction }),
    "BC250-CU-001": () => ({ summary: text.cuOperationFailed, cause: text.cuCause, action: text.cuGuidance }),
    "BC250-FAN-001": () => ({ summary: text.fanOperationFailed, cause: text.fanCause, action: text.fanGuidance }),
    "BC250-CPU-001": () => ({ summary: text.cpuOperationFailed, cause: text.cpuCause, action: text.cpuGuidance }),
    "BC250-CPUTOOL-001": () => ({ summary: text.cpuVerifyFailed, cause: text.cpuVerifyCause, action: text.cpuVerifyAction }),
    "BC250-CMD-001": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
    "BC250-CONFIG-001": () => ({ summary: text.gpuOperationFailed, cause: text.gpuCause, action: text.gpuAction }),
    "BC250-SERVICE-003": () => ({ summary: text.gpuOperationFailed, cause: text.gpuCause, action: text.gpuAction }),
    "BC250-HW-001": () => ({ summary: text.error, cause: text.unknownCause, action: text.retryGuidance }),
    "BC250-PERM-001": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
    "BC250-AUTH-002": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
    "BC250-TTM-001": () => ({ summary: text.ttmFailed, cause: text.ttmCause, action: text.ttmAction }),
};
const codeByMarker = new Map();
for (const entry of errorCatalog.codes)
    for (const marker of entry.markers)
        codeByMarker.set(marker, entry.code);
function diagnoseError(value) {
    const raw = String(value ?? "");
    let code = "";
    for (const marker of errorCatalog.markers_longest_first) {
        if (raw.includes(marker)) {
            code = codeByMarker.get(marker) ?? "";
            break;
        }
    }
    if (!code) {
        // No marker: the message came from something other than our helpers.
        const lower = raw.toLowerCase();
        if (lower.includes("timed out") || lower.includes("timeout"))
            code = "BC250-TIMEOUT-001";
        else if (lower.includes("protocol") && lower.includes("incompat"))
            code = "BC250-PROTOCOL-001";
        else if (lower.includes("helper") && (lower.includes("missing") || lower.includes("protected") || lower.includes("ownership") || lower.includes("permission")))
            code = "BC250-HELPER-001";
        else if (lower.includes("already") && (lower.includes("running") || lower.includes("operation")))
            code = "BC250-BUSY-001";
        else if (lower.includes("d-bus"))
            code = "BC250-DBUS-001";
        else if (lower.includes("governor"))
            code = "BC250-GPU-001";
        else if (lower.includes("umr") || lower.includes("wgp") || lower.includes("cu table"))
            code = "BC250-CU-001";
        else if (lower.includes("pwm") || lower.includes("nct"))
            code = "BC250-FAN-001";
        else if (lower.includes("bc250-detect") || lower.includes("stress"))
            code = "BC250-CPU-001";
    }
    const wording = wordingFor[code];
    if (!wording)
        return { code: code || "BC250-GENERAL-001", summary: text.error, cause: text.unknownCause, action: text.retryGuidance };
    return { code, ...wording() };
}
const CODE_TOKEN = /\b(QUICK_ACCESS_[A-Z0-9_]+|HARDWARE_CONTEXT)(?=:)/;
const localized = (key, fallback) => text[key] || fallback;
function describeFailure(failure) {
    const raw = String(failure.error ?? "");
    const given = failure.diagnosis;
    if (given?.code) {
        return { code: given.code, title: localized(given.title, text.error), hint: localized(given.hint, text.retryGuidance), desktopCode: given.desktop_code ?? "", exitCode: given.exit_code, raw };
    }
    const legacy = diagnoseError(raw);
    return { code: failure.error_code || CODE_TOKEN.exec(raw)?.[1] || "QUICK_ACCESS_OPERATION_FAILED", title: legacy.summary, hint: legacy.action, desktopCode: legacy.code, raw };
}
// One line for a toast or a compact note: what failed and the code to quote.
const failureLine = (failure) => { const view = describeFailure(failure); return `${view.title} · ${view.code}`; };
function failureDetails(view) {
    const lines = [`${text.diagnosticCode}: ${view.code}`];
    if (view.desktopCode)
        lines.push(`${text.desktopCode}: ${view.desktopCode}`);
    if (view.exitCode != null)
        lines.push(`${text.exitStatus}: ${view.exitCode}`);
    return `${lines.join("\n")}\n\n${view.raw}`;
}
// A call that never came back as a result: the backend crashed, Decky
// restarted it, or the panel gave up waiting. The backend turns its own
// exceptions into QUICK_ACCESS_BACKEND, so a rejection always means this.
// Mirrors QUICK_ACCESS_NO_RESPONSE in main.py's ERROR_CODES (a test compares).
const NO_RESPONSE = { code: "QUICK_ACCESS_NO_RESPONSE", title: "noResponseFailed", hint: "noResponseAction", desktop_code: "BC250-GENERAL-001" };
const failed = (error) => ({ ok: false, error: error instanceof Error ? error.message : String(error ?? text.error), error_code: NO_RESPONSE.code, diagnosis: NO_RESPONSE });
// status() can wait behind a long write, but a call that never settles must
// not stop polling for the rest of the session.
const STATUS_TIMEOUT_MS = 60000;
function withTimeout(promise, ms) {
    return new Promise((resolve, reject) => {
        const timer = globalThis.setTimeout(() => reject(new Error(`No answer within ${ms / 1000} s`)), ms);
        promise.then((value) => { globalThis.clearTimeout(timer); resolve(value); }, (error) => { globalThis.clearTimeout(timer); reject(error); });
    });
}
async function copyText(value) {
    try {
        await globalThis.navigator.clipboard.writeText(value);
        return true;
    }
    catch { /* Steam's browser may refuse; try the older route */ }
    try {
        const area = document.createElement("textarea");
        area.value = value;
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        const copied = document.execCommand("copy");
        area.remove();
        return copied;
    }
    catch {
        return false;
    }
}
const validMasks = (value) => Array.isArray(value) && value.length === 4 && value.every((mask) => Number.isInteger(mask) && mask >= 0 && mask <= 31);
const countWgps = (masks) => masks.reduce((total, mask) => total + [0, 1, 2, 3, 4].filter((bit) => Boolean(mask & (1 << bit))).length, 0);
const sameMasks = (a, b) => a.length === b.length && a.every((mask, index) => mask === b[index]);
const BYTE_UNITS = ["B", "KB", "MB", "GB", "TB"];
function formatBytes(value) {
    if (value == null || !Number.isFinite(value) || value < 0)
        return "—";
    let amount = value;
    let unit = 0;
    while (amount >= 1024 && unit < BYTE_UNITS.length - 1) {
        amount /= 1024;
        unit += 1;
    }
    return `${amount.toFixed(unit === 0 ? 0 : 1)} ${BYTE_UNITS[unit]}`;
}
function masksFromTarget(target, targets) {
    const masks = [7, 7, 7, 7];
    // 12 WGPs are always on; the ladder decides how many more there can be.
    const lowest = 24;
    const highest = 40;
    let extra = Math.max(0, Math.min((highest - lowest) / 2, target / 2 - lowest / 2));
    for (let wgp = 3; wgp < 5 && extra > 0; wgp += 1)
        for (let row = 0; row < 4 && extra > 0; row += 1) {
            masks[row] |= 1 << wgp;
            extra -= 1;
        }
    return masks;
}
let runningGame = null;
const runningGameListeners = new Set();
const gameStoreListeners = new Set();
const runningInstances = new Map();
function setRunningGame(game) {
    runningGame = game;
    runningGameListeners.forEach((listener) => listener(game));
}
function notifyGameStore() { gameStoreListeners.forEach((listener) => listener()); }
function useRunningGame() {
    const [game, setGame] = SP_REACT.useState(runningGame);
    SP_REACT.useEffect(() => { runningGameListeners.add(setGame); return () => { runningGameListeners.delete(setGame); }; }, []);
    return game;
}
function appName(appId) {
    try {
        const name = globalThis.appStore?.GetAppOverviewByAppID?.(appId)?.display_name;
        if (name)
            return String(name);
    }
    catch { /* the Steam store can be unavailable for a moment */ }
    return `App ${appId}`;
}
// The desktop Fans page's default names (DEFAULT_FAN_PROFILES), by Decky preset key.
const SHIPPED_FAN_NAMES = { quiet: "Quiet", balanced: "Balanced", boost: "Maximum" };
function presetLabel(key, presets) {
    if (!key)
        return text.unchanged;
    if (key === "automatic")
        return text.automatic;
    const exported = presets?.find((preset) => preset.key === key)?.name;
    // A Fans-page name left at its default arrives in English: use the panel's own.
    if (exported && SHIPPED_FAN_NAMES[key] !== exported)
        return exported;
    return key === "quiet" ? text.fanQuiet : key === "balanced" ? text.fanBalanced : key === "boost" ? text.fanBoost : key;
}
// The built-in ladder arrives with English names; a name the player gave a card on
// the desktop is shown as written, the built-in ones in the panel's language.
const BUILT_IN_GPU_NAMES = {
    Balanced: () => text.profileBalanced, Gaming: () => text.profileGaming, Benchmark: () => text.profileBenchmark,
};
function gpuProfileName(profile) {
    const builtIn = /^(oberon-\d+|balanced|gaming|benchmark)$/.test(profile.key) ? BUILT_IN_GPU_NAMES[profile.name] : undefined;
    return builtIn ? builtIn() : profile.name;
}
function gpuLabel(key, profiles) {
    if (!key)
        return text.unchanged;
    const found = profiles?.find((profile) => profile.key === key);
    if (found)
        return gpuProfileName(found);
    if (key === "balanced")
        return text.profileBalanced;
    if (key === "gaming")
        return text.profileGaming;
    if (key === "benchmark")
        return text.profileBenchmark;
    return key.startsWith("oberon-") ? `${key.slice(7)} MHz` : key;
}
async function onGameStart(appId, name, refresh = false) {
    setRunningGame({ appId, name });
    try {
        const result = await gameStarted(appId, name, refresh);
        if (result.ok === false)
            toaster.toast({ title: `BC250 · ${name}`, body: `${text.gameProfileNotApplied}: ${failureLine(result)}` });
        else if (result.applied)
            toaster.toast({ title: `BC250 · ${name}`, body: `${text.gameProfileApplied}${result.gpu ? ` · GPU ${gpuLabel(result.gpu)}` : ""}${result.fan ? ` · ${text.fans} ${presetLabel(result.fan)}` : ""}` });
    }
    catch (error) {
        toaster.toast({ title: `BC250 · ${name}`, body: `${text.gameProfileNotApplied}: ${failureLine(failed(error))}` });
    }
    finally {
        notifyGameStore();
    }
}
async function onGameStop(appId) {
    if (runningGame?.appId === appId)
        setRunningGame(null);
    try {
        const result = await gameStopped(appId);
        if (result.ok === false)
            toaster.toast({ title: "BC250", body: failureLine(result) });
        else if (result.restored)
            toaster.toast({ title: `BC250 · ${result.name || appName(Number(appId))}`, body: text.gameProfileRestored });
    }
    catch (error) {
        toaster.toast({ title: "BC250", body: failureLine(failed(error)) });
    }
    finally {
        notifyGameStore();
    }
}
function onAppLifetime(update) {
    const appId = String(update.unAppID ?? "");
    if (!appId || appId === "0")
        return;
    // A launcher and its game can be two instances of one app: the profile
    // stays on until the last of them ends.
    const instances = runningInstances.get(appId) ?? new Set();
    if (update.bRunning) {
        const first = instances.size === 0;
        instances.add(update.nInstanceID);
        runningInstances.set(appId, instances);
        if (first)
            void onGameStart(appId, appName(update.unAppID));
        return;
    }
    instances.delete(update.nInstanceID);
    if (instances.size === 0) {
        runningInstances.delete(appId);
        void onGameStop(appId);
    }
}
// The accent recolors every selected/active/primary-action surface in the
// interface (active tab, selected profile, primary button, section icons
// that used the brand color) — everything that isn't a fixed per-module
// identity color (CPU=blue, GPU=purple, Fan=cyan stay put). It never touches
// the controller focus ring, which is fixed white (tokens.colors.focus) on
// purpose: that ring means "this is where the pad is right now" and must
// read the same no matter which accent is active.
const ACCENT_KEYS = ["blue", "orange", "cyan", "white", "purple", "green"];
const ACCENT_SWATCHES = {
    blue: { focus: tokens.colors.blue, focus_soft: tokens.colors.blue_soft, label: text.accentBlue },
    orange: { focus: tokens.colors.orange, focus_soft: tokens.colors.orange_soft, label: text.accentOrange },
    cyan: { focus: tokens.colors.cyan, focus_soft: tokens.colors.cyan_soft, label: text.accentCyan },
    white: { focus: "#FFFFFF", focus_soft: "rgba(255, 255, 255, 0.18)", label: text.accentWhite },
    purple: { focus: tokens.colors.purple, focus_soft: tokens.colors.purple_soft, label: text.accentPurple },
    green: { focus: tokens.colors.green, focus_soft: tokens.colors.green_soft, label: text.accentGreen },
};
const REFRESH_INTERVAL_OPTIONS = [2000, 5000, 10000, 30000];
const DEFAULT_SETTINGS = { accent: "blue", refreshIntervalMs: 5000, sensorLayout: "grid" };
// GDDR6 monitoring as on the desktop: nothing is read until the player asks,
// and each live session ends itself after ten minutes. The SMU it reads
// through is shared with the GPU governor and the CPU overclock, so it is not
// a setting that stays on. Module scope: the panel remounts with Quick Access.
const GDDR6_SESSION_MS = 10 * 60 * 1000;
let gddr6LiveUntil = 0;
const SETTINGS_STORAGE_KEY = "bc250-quick-access:settings";
function loadSettings() {
    try {
        const raw = globalThis.localStorage?.getItem(SETTINGS_STORAGE_KEY);
        if (!raw)
            return DEFAULT_SETTINGS;
        const parsed = JSON.parse(raw);
        return {
            accent: ACCENT_KEYS.includes(parsed.accent) ? parsed.accent : DEFAULT_SETTINGS.accent,
            refreshIntervalMs: REFRESH_INTERVAL_OPTIONS.includes(parsed.refreshIntervalMs)
                ? parsed.refreshIntervalMs : DEFAULT_SETTINGS.refreshIntervalMs,
            sensorLayout: parsed.sensorLayout === "list" ? "list" : "grid",
        };
    }
    catch {
        return DEFAULT_SETTINGS;
    }
}
function saveSettings(settings) {
    try {
        globalThis.localStorage?.setItem(SETTINGS_STORAGE_KEY, JSON.stringify(settings));
    }
    catch { /* best-effort only */ }
}
const VRAM_PENDING_STORAGE_KEY = "bc250-quick-access:vram-pending";
function loadVramPending() {
    try {
        const raw = globalThis.localStorage?.getItem(VRAM_PENDING_STORAGE_KEY);
        if (!raw)
            return null;
        const parsed = JSON.parse(raw);
        return typeof parsed.mb === "number" && typeof parsed.bootId === "string" ? parsed : null;
    }
    catch {
        return null;
    }
}
function saveVramPending(record) {
    try {
        if (record)
            globalThis.localStorage?.setItem(VRAM_PENDING_STORAGE_KEY, JSON.stringify(record));
        else
            globalThis.localStorage?.removeItem(VRAM_PENDING_STORAGE_KEY);
    }
    catch { /* best-effort only */ }
}
const SettingsContext = SP_REACT.createContext({
    settings: DEFAULT_SETTINGS, setSettings: () => { },
    gddr6: { live: false, minutesLeft: 0, setLive: () => { }, merge: () => { } },
});
// The player's accent, for the surfaces that used to be a fixed green.
function useAccent() {
    return ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
}
// Lucide's default stroke is 2; navigation icons are drawn finer.
const NAV_STROKE = 1.25;
function PadButton({ children, disabled = false, onActivate, style, preferredFocus = false, label }) {
    const [focused, setFocused] = SP_REACT.useState(false);
    const locked = SP_REACT.useRef(false);
    const activate = () => {
        if (disabled || locked.current)
            return;
        locked.current = true;
        onActivate();
        globalThis.setTimeout(() => { locked.current = false; }, 180);
    };
    return (SP_JSX.jsx(DFL.Button, { "aria-label": label, disabled: disabled, focusable: !disabled, onClick: activate, onOKButton: activate, preferredFocus: preferredFocus, onGamepadFocus: () => setFocused(true), onGamepadBlur: () => setFocused(false), style: {
            background: tokens.colors.panel_raised,
            borderRadius: 6,
            boxSizing: "border-box",
            color: tokens.colors.text,
            outline: "none",
            transition: "border-color 90ms ease",
            ...style,
            opacity: disabled ? .38 : (style?.opacity ?? 1),
            border: focused ? `1px solid ${tokens.colors.focus}` : (style?.border ?? `1px solid ${tokens.colors.border}`),
            boxShadow: focused ? `inset 0 0 0 1px ${tokens.colors.focus_soft}` : "none",
        }, children: children }));
}
function SectionTitle({ kind, title, trailing }) {
    const accent = ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const data = {
        gpu: [SP_JSX.jsx(FaMicrochip, {}), accent.focus, accent.focus_soft],
        cu: [SP_JSX.jsx(FaTh, {}), accent.focus, accent.focus_soft],
        cpu: [SP_JSX.jsx(FaBolt, {}), accent.focus, accent.focus_soft],
        fan: [SP_JSX.jsx(FaFan, {}), accent.focus, accent.focus_soft],
        power: [SP_JSX.jsx(FaBolt, {}), accent.focus, accent.focus_soft],
        memory: [SP_JSX.jsx(FaMemory, {}), tokens.colors.green, tokens.colors.green_soft],
        storage: [SP_JSX.jsx(FaHdd, {}), tokens.colors.green, tokens.colors.green_soft],
        sleep: [SP_JSX.jsx(FaMoon, {}), accent.focus, accent.focus_soft],
        settings: [SP_JSX.jsx(FaCog, {}), accent.focus, accent.focus_soft],
        game: [SP_JSX.jsx(FaGamepad, {}), accent.focus, accent.focus_soft],
    }[kind];
    return SP_JSX.jsxs("div", { style: { alignItems: "center", display: "flex", gap: 6, margin: "0 2px 6px" }, children: [SP_JSX.jsx("span", { style: { alignItems: "center", background: data[2], borderRadius: 4, color: data[1], display: "flex", fontSize: 10, height: 16, justifyContent: "center", width: 16 }, children: data[0] }), SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, flex: 1, fontSize: 10, fontWeight: 650, letterSpacing: ".05em" }, children: title }), trailing] });
}
const noticeButton = { fontSize: 10, minHeight: 30, padding: "4px 8px" };
function Notice({ failure, dismiss }) {
    const [open, setOpen] = SP_REACT.useState(false);
    const view = describeFailure(failure);
    const details = failureDetails(view);
    const copy = async () => { toaster.toast({ title: view.code, body: await copyText(details) ? text.copied : text.copyFailed }); };
    return SP_JSX.jsxs("div", { role: "alert", style: { background: tokens.colors.red_soft, border: `1px solid ${tokens.colors.red}`, borderRadius: 8, marginBottom: 10, padding: 9 }, children: [SP_JSX.jsxs("div", { style: { display: "flex", gap: 7 }, children: [SP_JSX.jsx(FaExclamationTriangle, { color: tokens.colors.red, style: { flexShrink: 0, marginTop: 2 } }), SP_JSX.jsxs("div", { style: { minWidth: 0 }, children: [SP_JSX.jsx("b", { style: { fontSize: 11 }, children: view.title }), SP_JSX.jsx("div", { style: { color: tokens.colors.red, fontFamily: "monospace", fontSize: 9, marginTop: 3, overflowWrap: "anywhere" }, children: view.code }), SP_JSX.jsxs("div", { style: { color: tokens.colors.muted, fontSize: 10, marginTop: 4 }, children: [SP_JSX.jsxs("b", { children: [text.next, ":"] }), " ", view.hint] })] })] }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", style: { display: "flex", gap: 6, marginTop: 7 }, children: [SP_JSX.jsx(PadButton, { onActivate: () => setOpen(!open), style: noticeButton, children: open ? text.hide : text.details }), open ? SP_JSX.jsx(PadButton, { onActivate: () => void copy(), style: noticeButton, children: text.copyDetails }) : null, SP_JSX.jsx(PadButton, { onActivate: dismiss, style: noticeButton, children: text.close })] }), open ? SP_JSX.jsx("pre", { style: { background: tokens.colors.console_bg, color: tokens.colors.red, fontSize: 9, margin: "7px 0 0", overflowWrap: "anywhere", padding: 6, whiteSpace: "pre-wrap" }, children: details }) : null] });
}
// The same failure where a full notice would crowd a card: title and code,
// optionally the helper's own reason, and the next step. Details stay in the
// notice at the top of the panel.
function InlineError({ failure, reason = false }) {
    const view = describeFailure(failure);
    const said = reason ? view.raw.replace(/^(?:ERR\s+)?(?:(?:QUICK_ACCESS_[A-Z0-9_]+|HARDWARE_CONTEXT):\s*)+/, "") : "";
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.red_soft, border: `1px solid ${tokens.colors.red}`, borderRadius: 6, color: tokens.colors.red, fontSize: 9, lineHeight: 1.35, marginBottom: 7, overflowWrap: "anywhere", padding: "6px 8px" }, children: [SP_JSX.jsx("b", { children: view.title }), " \u00B7 ", SP_JSX.jsx("span", { style: { fontFamily: "monospace" }, children: view.code }), said ? SP_JSX.jsx("div", { style: { color: tokens.colors.muted, marginTop: 3 }, children: said }) : null, SP_JSX.jsx("div", { style: { color: tokens.colors.muted, marginTop: 3 }, children: view.hint })] });
}
// The installed governor's service, under the frequency controls it serves.
// Every change is confirmed first and read back by the root helper, which
// picks the unit itself and refuses while both governors run.
function GovernorServiceRow({ state, busy, execute }) {
    ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const target = state.gpu_service_target ?? "";
    const name = target === "oberon" ? "Oberon" : target === "cyan" ? "Cyan Skillfish" : "";
    const installed = Boolean(state.gpu_service_installed && target);
    const running = Boolean(state.gpu_service_active);
    const atBoot = Boolean(state.gpu_service_enabled);
    const conflict = Boolean(state.gpu_service_conflict);
    const confirm = (enable) => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: enable ? text.enableService : text.disableService, strDescription: (enable ? text.enableServiceHint : text.disableServiceHint).replace("{name}", name), strOKButtonText: enable ? text.enableService : text.disableService, bDestructiveWarning: !enable, onOK: () => void execute(`GPU · ${text.governorService}`, () => setGpuGovernorService(enable), "gpu") }));
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 8, marginTop: 6, padding: "9px 9px 9px" }, children: [SP_JSX.jsx("div", { style: { color: tokens.colors.text, fontSize: 11, fontWeight: 650, margin: "0 2px 8px" }, children: text.governorService }), SP_JSX.jsxs(ActionRow, { height: 32, children: [SP_JSX.jsx(Action, { label: text.enableService, primary: installed && !running, disabled: busy || !installed || conflict || (running && atBoot), onActivate: () => confirm(true) }), SP_JSX.jsx(Action, { label: text.disableService, danger: true, disabled: busy || !installed || conflict || (!running && !atBoot), onActivate: () => confirm(false) })] })] });
}
// Cyan's commented TOML points above 2000 MHz, as the switch it is. It sits at
// the top of "More frequencies", next to the points it unlocks. It asks first,
// and a cancelled question puts the switch back where the file is.
function HighPointsSwitch({ state, busy, execute }) {
    const cyanActive = state.gpu_governor === "cyan";
    const enabled = (state.gpu_safe_point_ceilings ?? []).length > 0;
    const [revision, setRevision] = SP_REACT.useState(0);
    const request = (next) => {
        if (next === enabled)
            return;
        DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: next ? text.enableHighPoints : text.disableHighPoints, strDescription: text.highFrequencyPointsHint, strOKButtonText: next ? text.enableHighPoints : text.disableHighPoints, bDestructiveWarning: next, onOK: () => void execute(text.highFrequencyPoints, () => setGpuHighFrequencyPoints(next), "gpu"), onCancel: () => setRevision((value) => value + 1) }));
    };
    return SP_JSX.jsx(SwitchRow, { label: text.unlockFrequencies, description: cyanActive ? text.highFrequencyPoints : text.highFrequencyCyanOnly, checked: enabled, danger: true, disabled: busy || !cyanActive, onChange: request }, `${revision}-${enabled}`);
}
function Action({ label, disabled, primary, danger, onActivate }) {
    const accent = ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    return SP_JSX.jsx(PadButton, { disabled: disabled, onActivate: onActivate, style: {
            background: danger ? tokens.colors.red_soft : primary ? accent.focus : tokens.colors.panel_raised,
            border: `1px solid ${danger ? tokens.colors.red_soft : primary ? accent.focus : tokens.colors.border}`,
            color: danger ? tokens.colors.red : primary ? tokens.colors.selection : tokens.colors.text,
            alignItems: "center", boxSizing: "border-box", display: "flex", flex: 1, fontSize: 10, fontWeight: primary ? 700 : 600, height: "100%", minHeight: 32, justifyContent: "center", lineHeight: 1.15, minWidth: 0, padding: "4px 7px", textAlign: "center", whiteSpace: "normal", width: "100%",
        }, children: label });
}
function ActionRow({ children, marginBottom = 0, height = 36 }) {
    return SP_JSX.jsx(DFL.Focusable, { "flow-children": "right", style: { alignItems: "stretch", display: "flex", gap: 6, height, marginBottom, minHeight: height, width: "100%" }, children: children });
}
function CompactSlider({ label, value, suffix, min, max, step, disabled, onChange, formatValue }) {
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, marginBottom: 4, padding: "4px 8px 0" }, children: [SP_JSX.jsxs("div", { style: { alignItems: "baseline", display: "flex", justifyContent: "space-between", marginBottom: -2 }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 9 }, children: label }), SP_JSX.jsxs("b", { style: { color: tokens.colors.text, fontSize: 11 }, children: [formatValue ? formatValue(value) : value, suffix] })] }), SP_JSX.jsx(DFL.SliderField, { label: "", layout: "below", childrenContainerWidth: "max", bottomSeparator: "none", highlightOnFocus: true, value: value, min: min, max: max, step: step, minimumDpadGranularity: step, validValues: "steps", showValue: false, disabled: disabled, onChange: onChange })] });
}
function estimateCpuVid(frequency, scale, model) {
    if (!model)
        return null;
    if (frequency < model.floor_mhz)
        return null;
    const p = model.p_base + scale * model.p_scale;
    const q = model.q_base + scale * model.q_scale;
    return Math.round(model.square * frequency * frequency + p * frequency + q);
}
function CuMatrix({ live, driver, draft, disabled, change, minimum }) {
    const active = countWgps(draft);
    const cells = cuRows.flatMap((rowName, row) => [0, 1, 2, 3, 4].map((wgp) => {
        const selected = Boolean(draft[row] & (1 << wgp));
        const routed = Boolean(live[row] & (1 << wgp));
        const inDriver = Boolean(driver[row] & (1 << wgp));
        const pending = selected !== routed;
        const token = selected ? inDriver ? "D+" : "S+" : inDriver ? "D!" : "—";
        const color = pending ? tokens.colors.amber : selected ? inDriver ? tokens.colors.green : tokens.colors.cyan : inDriver ? tokens.colors.red : tokens.colors.disabled_text;
        const background = pending ? tokens.colors.amber_soft : selected ? inDriver ? tokens.colors.green_soft : tokens.colors.cyan_soft : inDriver ? tokens.colors.red_soft : tokens.colors.panel_raised;
        return SP_JSX.jsxs(PadButton, { label: `${rowName} WGP ${wgp} ${token}`, disabled: disabled, preferredFocus: row === 0 && wgp === 0, onActivate: () => { if (selected && active <= 12) {
                minimum();
                return;
            } const next = draft.slice(); next[row] = selected ? next[row] & ~(1 << wgp) : next[row] | (1 << wgp); change(next); }, style: { alignItems: "center", background, border: `1px solid ${pending ? tokens.colors.amber : tokens.colors.border}`, color, display: "flex", flexDirection: "column", fontSize: 9, fontWeight: 700, height: 30, justifyContent: "center", lineHeight: 1, minWidth: 0, padding: 0, width: "100%" }, children: [SP_JSX.jsxs("span", { style: { color: tokens.colors.muted, fontSize: 8, opacity: .72 }, children: [row, ".", wgp] }), SP_JSX.jsx("span", { style: { color, marginTop: 2 }, children: token })] }, `${rowName}-${wgp}`);
    }));
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 8, boxSizing: "border-box", display: "grid", gap: 4, gridTemplateColumns: "repeat(5,minmax(0,1fr))", padding: 7, width: "100%" }, children: cells }), SP_JSX.jsx("div", { style: { color: tokens.colors.muted, display: "flex", fontSize: 10, gap: 8, margin: "6px 0" }, children: [[tokens.colors.green, "D+"], [tokens.colors.cyan, "S+"], [tokens.colors.amber, text.pending], [tokens.colors.red, "D!"]].map(([color, label]) => SP_JSX.jsxs("span", { style: { alignItems: "center", display: "flex", gap: 3 }, children: [SP_JSX.jsx("i", { style: { background: color, borderRadius: 2, height: 7, width: 7 } }), label] }, label)) })] });
}
function MetricTile({ label, value, row = false, status }) {
    const statusStyle = status ? { overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" } : {};
    if (row) {
        return SP_JSX.jsxs("div", { style: { alignItems: "center", display: "flex", justifyContent: "space-between", padding: "7px 9px" }, children: [SP_JSX.jsx("span", { title: status, style: { color: tokens.colors.subtle, fontSize: 9, ...statusStyle }, children: status ?? label }), SP_JSX.jsx("span", { style: { fontSize: 11, fontWeight: 650, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: value })] });
    }
    return SP_JSX.jsxs("div", { style: { minWidth: 0, padding: "7px 8px" }, children: [SP_JSX.jsx("div", { title: status, style: { color: tokens.colors.subtle, fontSize: 8, ...statusStyle }, children: status ?? label }), SP_JSX.jsx("div", { style: { fontSize: 11, fontWeight: 650, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: value })] });
}
function MetricGrid({ tiles, status }) {
    const { settings } = SP_REACT.useContext(SettingsContext);
    const list = settings.sensorLayout === "list";
    return SP_JSX.jsx("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 6, display: "grid", gridTemplateColumns: list ? "1fr" : "1fr 1fr", marginBottom: 10, overflow: "hidden" }, children: tiles.map((tile, index) => SP_JSX.jsx("div", { style: { minWidth: 0, borderLeft: !list && index % 2 === 1 ? `1px solid ${tokens.colors.border}` : "none", borderTop: index >= (list ? 1 : 2) ? `1px solid ${tokens.colors.border}` : "none" }, children: SP_JSX.jsx(MetricTile, { label: tile.label, value: tile.value, row: list, status: index === 0 ? status : undefined }) }, tile.label)) });
}
function UsageBar({ label, used, total, color }) {
    const percent = used != null && total != null && total > 0 ? Math.min(100, Math.round((used / total) * 100)) : null;
    return SP_JSX.jsxs("div", { style: { marginBottom: 8 }, children: [SP_JSX.jsxs("div", { style: { alignItems: "baseline", display: "flex", fontSize: 9, justifyContent: "space-between", marginBottom: 3 }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: label }), SP_JSX.jsxs("span", { style: { color: tokens.colors.text, fontWeight: 650 }, children: [used != null && total != null ? `${formatBytes(used)} / ${formatBytes(total)}` : "—", percent != null ? ` · ${percent}%` : ""] })] }), SP_JSX.jsx("div", { style: { background: tokens.colors.progress_track, borderRadius: 3, height: 6, overflow: "hidden", width: "100%" }, children: SP_JSX.jsx("div", { style: { background: color, height: "100%", width: `${percent ?? 0}%` } }) })] });
}
function StatusRow({ label, value, active }) {
    const color = active == null ? tokens.colors.subtle : active ? tokens.colors.green : tokens.colors.disabled_text;
    return SP_JSX.jsxs("div", { style: { alignItems: "center", display: "flex", fontSize: 10, justifyContent: "space-between", padding: "7px 9px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: label }), SP_JSX.jsx("span", { style: { color, fontWeight: 650 }, children: value })] });
}
// Logical CPUs grouped by physical core. The panel used to draw every SMT
// thread as its own "core" (12 tiles for 6 cores), and the die's two locked
// cores not at all. A core's id is its die position, so a missing id is a
// locked core.
function physicalCores(cores, slots) {
    const known = cores.some((entry) => typeof entry.core_id === "number");
    if (!known)
        return cores.map((entry, index) => ({ id: index, threads: [entry] }));
    const total = Math.max(slots ?? 8, ...cores.map((entry) => (entry.core_id ?? 0) + 1));
    return Array.from({ length: total }, (_unused, id) => ({ id, threads: cores.filter((entry) => entry.core_id === id) }));
}
function CoreGrid({ cores, slots }) {
    const accent = useAccent();
    if (!cores.length)
        return null;
    const groups = physicalCores(cores, slots);
    const active = groups.filter((group) => group.threads.length > 0).length;
    // An idle thread reports the nominal clock, not a live one: a core shows
    // the clock of its busier thread, or the lower one when both idle.
    const busiest = (threads) => {
        const lead = threads.reduce((best, entry) => (entry.percent ?? -1) > (best?.percent ?? -1) ? entry : best, threads[0]);
        if ((lead?.percent ?? 0) >= 1)
            return lead;
        return threads.reduce((low, entry) => (entry.frequency_mhz ?? Infinity) < (low?.frequency_mhz ?? Infinity) ? entry : low, threads[0]);
    };
    // One column per physical core: the bar's height is the core's load, its
    // clock and number underneath. Locked cores keep their column, empty.
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, borderRadius: 6, marginBottom: 10, padding: "7px 8px 6px" }, children: [SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, marginBottom: 6 }, children: text.cpuCoresSummary.replace("{active}", String(active)).replace("{total}", String(groups.length)).replace("{threads}", String(cores.length)) }), SP_JSX.jsx("div", { style: { display: "grid", gap: 4, gridTemplateColumns: `repeat(${groups.length},minmax(0,1fr))` }, children: groups.map((group) => {
                    const locked = !group.threads.length;
                    const lead = locked ? undefined : busiest(group.threads);
                    const usage = group.threads.filter((entry) => entry.percent != null);
                    const load = usage.length ? Math.round(usage.reduce((sum, entry) => sum + (entry.percent ?? 0), 0) / usage.length) : 0;
                    const tone = load >= 85 ? tokens.colors.red : load >= 60 ? tokens.colors.amber : accent.focus;
                    return SP_JSX.jsxs("div", { title: locked ? text.cpuCoreLocked : `${load}%`, style: { alignItems: "center", display: "flex", flexDirection: "column", gap: 3, opacity: locked ? .4 : 1 }, children: [SP_JSX.jsx("div", { style: { alignItems: "flex-end", background: tokens.colors.panel, border: locked ? `1px dashed ${tokens.colors.border}` : "none", borderRadius: 3, display: "flex", height: 34, overflow: "hidden", width: "100%" }, children: locked ? null : SP_JSX.jsx("div", { style: { background: tone, height: `${Math.max(4, Math.min(100, load))}%`, transition: "height .4s ease", width: "100%" } }) }), SP_JSX.jsx("div", { style: { fontSize: 9, fontWeight: 650, whiteSpace: "nowrap" }, children: lead?.frequency_mhz != null ? (lead.frequency_mhz / 1000).toFixed(1) : "—" }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 8 }, children: group.id + 1 })] }, group.id);
                }) })] });
}
function SubNav({ value, onChange, items }) {
    return SP_JSX.jsx(DFL.Focusable, { "flow-children": "row", style: { display: "grid", gap: 5, gridTemplateColumns: `repeat(${items.length},minmax(0,1fr))`, marginBottom: 10 }, children: items.map((item) => {
            const active = item.key === value;
            return SP_JSX.jsx(PadButton, { label: item.label, onActivate: () => onChange(item.key), style: { alignItems: "center", background: active ? item.colorSoft : tokens.colors.panel_alt, border: `1px solid ${active ? item.color : tokens.colors.border}`, color: active ? item.color : tokens.colors.subtle, display: "flex", fontSize: 18, height: 36, justifyContent: "center", padding: 0 }, children: item.icon }, item.key);
        }) });
}
// The GDDR6 panel's own switch, one slim row: on starts a live session (and,
// quietly, this boot's SMU patch when it is missing); off stops every GDDR6
// read, so nothing reaches the SMU for it until it is turned on again.
// The one switch design of the whole panel: the name on the left, an optional
// quiet description under it, and a slim pill on the right -- off is dark with
// a grey knob, on takes the accent (red for a dangerous setting). A single
// controller stop that A toggles; Steam's own ToggleField is no longer used.
function SwitchRow({ label, description, checked, disabled = false, danger = false, onChange }) {
    const accent = useAccent();
    const tone = danger ? tokens.colors.red : accent.focus;
    return SP_JSX.jsxs(PadButton, { label: label, disabled: disabled, onActivate: () => onChange(!checked), style: { alignItems: "center", background: "transparent", border: "none", display: "flex", gap: 10, justifyContent: "space-between", minHeight: 34, padding: "4px 8px", textAlign: "left", width: "100%" }, children: [SP_JSX.jsxs("span", { style: { display: "flex", flexDirection: "column", gap: 2, minWidth: 0 }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.text, fontSize: 11, fontWeight: 650 }, children: label }), description ? SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 9, fontWeight: 400, lineHeight: 1.3 }, children: description }) : null] }), SP_JSX.jsx("span", { style: { background: checked ? tone : tokens.colors.panel_raised, border: `1px solid ${checked ? tone : tokens.colors.border}`, borderRadius: 10, display: "inline-block", flex: "0 0 auto", height: 18, position: "relative", transition: "background .2s ease", width: 34 }, children: SP_JSX.jsx("span", { style: { background: checked ? "#FFFFFF" : tokens.colors.subtle, borderRadius: "50%", height: 14, left: checked ? 17 : 2, position: "absolute", top: 1, transition: "left .2s ease", width: 14 } }) })] });
}
function Gddr6Switch() {
    const { gddr6 } = SP_REACT.useContext(SettingsContext);
    return SP_JSX.jsx("div", { style: { margin: "2px 0 6px" }, children: SP_JSX.jsx(SwitchRow, { label: text.memoryMonitoring, checked: gddr6.live, onChange: gddr6.setLive }) });
}
// The switch sits OUTSIDE any ScrollStop: a ScrollStop is a Focusable with a
// no-op activate, and wrapped in one the controller landed on it and swallowed
// A -- the switch could be selected but never toggled. Only the read-only
// temperatures below it are a scroll stop.
function Gddr6Panel({ state }) {
    const panelContext = SP_REACT.useContext(SettingsContext);
    const accent = ACCENT_SWATCHES[panelContext.settings.accent];
    if (!panelContext.gddr6.live)
        return SP_JSX.jsx("div", { style: { marginBottom: 6 }, children: SP_JSX.jsx(Gddr6Switch, {}) });
    const chips = new Map(state.gddr6_chips?.map((chip) => [chip.chip, chip.temperature_c]));
    const available = state.gddr6_display_present || chips.size > 0;
    return SP_JSX.jsxs("div", { style: { marginBottom: 6 }, children: [SP_JSX.jsx(Gddr6Switch, {}), SP_JSX.jsx(ScrollStop, { children: !available
                    ? state.gddr6_patch_failure
                        ? SP_JSX.jsx(InlineError, { failure: state.gddr6_patch_failure, reason: true })
                        : SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, margin: "0 2px 6px" }, children: state.gddr6_reason === "GDDR6_PATCH_INACTIVE" ? text.gddr6Patching : text.gddr6Unavailable })
                    : SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(MetricGrid, { status: state.gddr6_waiting ? text.waitingForSample : undefined, tiles: [
                                    { label: "AVG", value: state.gddr6_average_c != null ? `${state.gddr6_average_c.toFixed(1)} °C` : "—" },
                                    { label: "HOTSPOT", value: state.gddr6_hotspot_c != null ? `${state.gddr6_hotspot_c.toFixed(1)} °C` : "—" },
                                ] }), SP_JSX.jsx("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 6, display: "grid", gap: 1, gridTemplateColumns: "repeat(4,minmax(0,1fr))", overflow: "hidden" }, children: Array.from({ length: 8 }, (_, chip) => SP_JSX.jsxs("div", { style: { background: chip === state.gddr6_hotspot_chip ? accent.focus_soft : tokens.colors.panel_raised, padding: "6px 7px" }, children: [SP_JSX.jsxs("div", { style: { color: tokens.colors.subtle, fontSize: 8 }, children: ["CHIP ", chip] }), SP_JSX.jsx("div", { style: { fontSize: 10, fontWeight: 650 }, children: chips.has(chip) ? `${chips.get(chip).toFixed(1)} °C` : "—" })] }, chip)) })] }) })] });
}
// Read-only sensor tiles are plain divs, and a Quick Access panel scrolls only
// to reveal the element the controller has focused: with nothing focusable
// under the sub-tabs, "down" had nowhere to go and every sensor below the
// fold was out of reach. Each block is a quiet focus stop -- outlined in the
// accent while focused, so the player sees where they are -- and an invisible
// stop at the very end carries the scroll to the bottom of the section.
function ScrollStop({ children, end = false }) {
    const accent = ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const [focused, setFocused] = SP_REACT.useState(false);
    const focusEvents = {
        onGamepadFocus: () => setFocused(true),
        onGamepadBlur: () => setFocused(false),
    };
    return SP_JSX.jsx(DFL.Focusable, { noFocusRing: true, onActivate: () => undefined, ...focusEvents, style: end
            ? { height: 16 }
            : { borderRadius: 8, boxShadow: focused ? `0 0 0 1px ${accent.focus}` : "none", marginBottom: 2, padding: 1, transition: "box-shadow 90ms ease" }, children: children ?? SP_JSX.jsx("span", {}) });
}
// A GPU or CPU profile as one card: its name and the figure it sets. The one in
// force carries the accent and a small dot in the corner.
function ProfileCard({ title, detail, current, disabled, preferredFocus, onActivate }) {
    const accent = useAccent();
    return SP_JSX.jsxs(PadButton, { label: title, disabled: disabled, preferredFocus: preferredFocus, onActivate: onActivate, style: { alignItems: "stretch", background: current ? accent.focus_soft : tokens.colors.panel_raised, border: `1px solid ${current ? accent.focus : tokens.colors.border}`, display: "flex", flexDirection: "column", gap: 3, height: 54, justifyContent: "center", minWidth: 0, padding: "7px 8px", position: "relative", textAlign: "left", width: "100%" }, children: [current ? SP_JSX.jsx("span", { style: { background: accent.focus, borderRadius: "50%", height: 6, position: "absolute", right: 8, top: 8, width: 6 } }) : null, SP_JSX.jsxs("span", { style: { display: "flex", flexDirection: "column", gap: 1, minWidth: 0 }, children: [SP_JSX.jsx("span", { style: { WebkitBoxOrient: "vertical", WebkitLineClamp: 2, color: current ? accent.focus : tokens.colors.text, display: "-webkit-box", fontSize: 10.5, fontWeight: 650, lineHeight: 1.15, overflow: "hidden", overflowWrap: "anywhere", paddingRight: current ? 8 : 0 }, children: title }), SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 8.5, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: detail })] })] });
}
// 500 -> "0.5", 1850 -> "1.85", 2000 -> "2": gigahertz without trailing zeros.
const ghz = (mhz) => String(Number((mhz / 1000).toFixed(2)));
// ---- the drawers of the settings tab -------------------------------------
// One look for what opens under a DisclosureRow: a quiet panel, small spaced
// labels, joined segmented choices instead of a row of separate buttons, and
// hairline dividers between groups.
function Drawer({ children }) {
    return SP_JSX.jsx("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 8, marginBottom: 8, padding: "8px 8px 6px" }, children: children });
}
function DrawerLabel({ children }) {
    return SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 8.5, fontWeight: 650, letterSpacing: ".08em", margin: "2px 2px 5px", textTransform: "uppercase" }, children: children });
}
function Divider() {
    return SP_JSX.jsx("div", { style: { background: tokens.colors.border_soft, height: 1, margin: "6px 0" } });
}
function Segmented({ options, value, onChange, disabled = false, columns }) {
    const accent = useAccent();
    return SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { background: tokens.colors.panel, borderRadius: 8, display: "grid", gap: 2, gridTemplateColumns: `repeat(${columns ?? options.length},minmax(0,1fr))`, marginBottom: 8, padding: 2 }, children: options.map((option) => {
            const selected = option.key === value;
            return SP_JSX.jsx(PadButton, { label: option.label, disabled: disabled, preferredFocus: selected, onActivate: () => onChange(option.key), style: { alignItems: "center", background: selected ? accent.focus_soft : "transparent", border: selected ? `1px solid ${accent.focus}` : "1px solid transparent", borderRadius: 6, color: selected ? accent.focus : tokens.colors.muted, display: "flex", fontSize: 10, fontWeight: 650, height: 28, justifyContent: "center", overflow: "hidden", padding: "0 4px", textOverflow: "ellipsis", whiteSpace: "nowrap", width: "100%" }, children: option.label }, option.key);
        }) });
}
// One header for every drop-down row of the GPU settings (more frequencies,
// voltage lab, kernel compatibility): the name on the left, which may shorten
// but never collides, the current choice as a small pill and the chevron on
// the right.
function DisclosureRow({ label, value, open, onActivate, disabled = false, warn = false }) {
    const accent = useAccent();
    const tone = warn ? tokens.colors.amber : accent.focus;
    return SP_JSX.jsxs(PadButton, { onActivate: onActivate, disabled: disabled, style: { alignItems: "center", display: "flex", fontSize: 11, gap: 10, height: 34, justifyContent: "space-between", marginBottom: 6, padding: "5px 10px", width: "100%" }, children: [SP_JSX.jsx("span", { style: { flex: "1 1 auto", minWidth: 0, overflow: "hidden", textAlign: "left", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: label }), SP_JSX.jsxs("span", { style: { alignItems: "center", display: "flex", flex: "0 0 auto", gap: 6 }, children: [value ? SP_JSX.jsx("span", { style: { background: warn ? tokens.colors.amber_soft : accent.focus_soft, borderRadius: 10, color: tone, fontSize: 9, fontWeight: 650, padding: "2px 8px", whiteSpace: "nowrap" }, children: value }) : null, SP_JSX.jsx("span", { style: { color: tone, fontSize: 10 }, children: open ? "▴" : "▾" })] })] });
}
const VOLTAGE_LEVELS = [0, 1, 2, 3];
const VOLTAGE_STEP_MV = 5;
const VOLTAGE_MAX_ABOVE_DEFAULT_MV = 60;
// The desktop's "Cyan kernel compatibility", for the same reason it is there:
// on a kernel without the BC-250 patches the way Cyan reads GPU usage decides
// whether it keeps answering. The "process" reading walks every open file of
// every program, so with a game open Cyan stops answering and the range, the
// high points and the voltage lab stop working with it. Switching to
// busy-flag from here is how it recovers without leaving Game Mode.
const COMPAT_SET_METHODS = ["smu", "kernel"];
const COMPAT_USAGE_METHODS = ["busy-flag", "process", "kernel"];
const COMPAT_TEMP_READ_METHODS = ["drm", "sysfs"];
function CyanCompatibility({ state, busy, execute }) {
    ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const current = state.gpu_compatibility ?? null;
    const [open, setOpen] = SP_REACT.useState(false);
    const [draft, setDraft] = SP_REACT.useState(null);
    const keyOf = (value) => `${value.set_method}:${value.usage_method}:${value.fix_metrics}:${value.fix_frequency}:${value.temp_read}`;
    const signature = current ? keyOf(current) : "";
    SP_REACT.useEffect(() => { setDraft(null); }, [signature]);
    if (state.gpu_governor === "oberon" || !current)
        return null;
    const value = draft ?? current;
    const changed = keyOf(value) !== signature;
    // Editable while Cyan is stopped, as on the desktop: a "kernel" choice this
    // kernel cannot serve is exactly what stops Cyan, so requiring it to run
    // made that choice impossible to undo from Game Mode.
    const cyanActive = state.gpu_governor !== "conflict" && state.gpu_service_target === "cyan" && Boolean(state.gpu_service_installed);
    const cyanRunningNow = state.gpu_governor === "cyan";
    const choose = (patch) => setDraft({ ...value, ...patch });
    const confirm = () => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.compatTitle, strDescription: text.compatConfirm, strOKButtonText: text.compatApply, onOK: () => void execute(`GPU · ${text.compatTitle}`, () => applyGpuCompatibility(value.set_method, value.usage_method, value.fix_metrics, value.fix_frequency, value.temp_read), "gpu") }));
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DisclosureRow, { label: text.compatTitle, value: `${current.set_method === "smu" ? "SMU" : "Kernel"} · ${current.usage_method}`, open: open, warn: current.usage_method === "process", onActivate: () => setOpen(!open) }), open ? SP_JSX.jsxs(Drawer, { children: [!cyanActive ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 9, margin: "0 2px 6px" }, children: text.compatNeedsCyan }) : null, cyanActive && !cyanRunningNow ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 9, margin: "0 2px 6px" }, children: text.compatStaged }) : null, SP_JSX.jsx(DrawerLabel, { children: text.compatSetMethod }), SP_JSX.jsx(Segmented, { disabled: busy || !cyanActive, value: value.set_method, onChange: (method) => choose({ set_method: method }), options: COMPAT_SET_METHODS.map((method) => ({ key: method, label: method === "smu" ? "SMU" : "Kernel" })) }), SP_JSX.jsx(DrawerLabel, { children: text.compatUsage }), SP_JSX.jsx(Segmented, { disabled: busy || !cyanActive, value: value.usage_method, onChange: (method) => choose({ usage_method: method }), options: COMPAT_USAGE_METHODS.map((method) => ({ key: method, label: method })) }), SP_JSX.jsx(DrawerLabel, { children: text.compatTemperature }), SP_JSX.jsx(Segmented, { disabled: busy || !cyanActive, value: value.temp_read, onChange: (method) => choose({ temp_read: method }), options: COMPAT_TEMP_READ_METHODS.map((method) => ({ key: method, label: method === "drm" ? "DRM" : "sysfs" })) }), value.usage_method === "process" ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 9, lineHeight: 1.35, margin: "-2px 2px 6px" }, children: text.compatProcessWarning }) : null, SP_JSX.jsx(Divider, {}), SP_JSX.jsx(SwitchRow, { label: text.compatFixMetrics, checked: value.fix_metrics, disabled: busy || !cyanActive, onChange: (checked) => choose({ fix_metrics: checked }) }), SP_JSX.jsx(SwitchRow, { label: text.compatFixFrequency, checked: value.fix_frequency, disabled: busy || !cyanActive, onChange: (checked) => choose({ fix_frequency: checked }) }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.35, margin: "2px 8px 8px" }, children: text.compatHint }), SP_JSX.jsxs(ActionRow, { marginBottom: 2, children: [SP_JSX.jsx(Action, { label: text.compatApply, primary: true, disabled: busy || !cyanActive || !changed, onActivate: confirm }), SP_JSX.jsx(Action, { label: text.voltageDiscard, disabled: busy || !changed, onActivate: () => setDraft(null) })] })] }) : null] });
}
// The desktop voltage drawer, cut down to what a controller can do safely:
// the governor curve or +10/+20/+30 mV on the points from 2000 MHz up, and a
// per-point nudge in 5 mV steps that can never go below the governor value
// or more than 60 mV above it. The helper re-checks every bound.
function VoltageLab({ state, busy, execute }) {
    const accent = ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const [open, setOpen] = SP_REACT.useState(false);
    const points = (state.gpu_voltage_points ?? []).filter((point) => point.frequency >= 2000);
    const [draft, setDraft] = SP_REACT.useState({});
    const signature = points.map((point) => `${point.frequency}:${point.voltage}`).join(",");
    SP_REACT.useEffect(() => { setDraft({}); }, [signature]);
    const cyanRunning = state.gpu_governor === "cyan" && Boolean(state.gpu_service_active ?? state.cyan_active);
    const level = state.gpu_voltage_level;
    const levelLabel = level == null ? text.voltageCustom : level === 0 ? text.voltageGovernor : `+${level * 10} mV`;
    if (state.gpu_governor === "oberon")
        return null;
    const valueOf = (point) => draft[point.frequency] ?? point.voltage;
    const floorOf = (point) => point.default || point.voltage;
    const nudge = (point, delta) => {
        const index = points.indexOf(point);
        const below = index > 0 ? valueOf(points[index - 1]) : 0;
        const above = index < points.length - 1 ? valueOf(points[index + 1]) : 1210;
        const next = Math.max(floorOf(point), below, Math.min(floorOf(point) + VOLTAGE_MAX_ABOVE_DEFAULT_MV, above, valueOf(point) + delta));
        setDraft({ ...draft, [point.frequency]: next });
    };
    const changed = points.filter((point) => valueOf(point) !== point.voltage);
    const confirmLevel = (value) => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.voltageLab, strDescription: text.voltageConfirm, strOKButtonText: value === 0 ? text.voltageGovernor : `+${value * 10} mV`, onOK: () => void execute(`GPU · ${text.voltageLab}`, () => applyGpuVoltageLevel(value), "gpu") }));
    const confirmPoints = () => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.voltageLab, strDescription: text.voltageConfirm, strOKButtonText: text.voltageApplyPoints, onOK: () => void execute(`GPU · ${text.voltageLab}`, () => applyGpuVoltagePoints(changed.map((point) => ({ frequency: point.frequency, voltage: valueOf(point) }))), "gpu") }));
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DisclosureRow, { label: text.voltageLab, value: points.length ? levelLabel : text.unavailable, open: open, disabled: !points.length, onActivate: () => setOpen(!open) }), open ? SP_JSX.jsxs(Drawer, { children: [!cyanRunning ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 9, margin: "0 2px 6px" }, children: text.voltageNeedsCyan }) : null, SP_JSX.jsx(DrawerLabel, { children: text.voltageLab }), SP_JSX.jsx(Segmented, { disabled: busy || !cyanRunning, value: level == null ? null : String(level), onChange: (key) => { if (Number(key) !== level)
                            confirmLevel(Number(key)); }, options: VOLTAGE_LEVELS.map((value) => ({ key: String(value), label: value === 0 ? text.voltageGovernor : `+${value * 10} mV` })) }), SP_JSX.jsx("div", { style: { background: tokens.colors.panel, borderRadius: 8, padding: "2px 8px" }, children: SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", children: points.map((point, index) => {
                                const value = valueOf(point);
                                const moved = value !== point.voltage;
                                return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", style: { alignItems: "center", borderTop: index ? `1px solid ${tokens.colors.border_soft}` : "none", display: "grid", gap: 6, gridTemplateColumns: "1fr 28px 64px 28px", padding: "5px 0" }, children: [SP_JSX.jsxs("span", { style: { color: tokens.colors.muted, fontSize: 10, fontWeight: 650 }, children: [ghz(point.frequency), " GHz"] }), SP_JSX.jsx(PadButton, { label: "-5 mV", disabled: busy || !cyanRunning || value <= floorOf(point), onActivate: () => nudge(point, -VOLTAGE_STEP_MV), style: { borderRadius: 14, fontSize: 13, height: 26, padding: 0, width: "100%" }, children: "\u2212" }), SP_JSX.jsxs("span", { style: { color: moved ? accent.focus : tokens.colors.text, fontSize: 11, fontWeight: 650, textAlign: "center" }, children: [value, " mV"] }), SP_JSX.jsx(PadButton, { label: "+5 mV", disabled: busy || !cyanRunning || value >= floorOf(point) + VOLTAGE_MAX_ABOVE_DEFAULT_MV, onActivate: () => nudge(point, VOLTAGE_STEP_MV), style: { borderRadius: 14, fontSize: 13, height: 26, padding: 0, width: "100%" }, children: "+" })] }, point.frequency);
                            }) }) }), SP_JSX.jsx("div", { style: { height: 8 } }), SP_JSX.jsxs(ActionRow, { marginBottom: 2, children: [SP_JSX.jsx(Action, { label: text.voltageApplyPoints, primary: true, disabled: busy || !cyanRunning || !changed.length, onActivate: confirmPoints }), SP_JSX.jsx(Action, { label: text.voltageDiscard, disabled: busy || !changed.length, onActivate: () => setDraft({}) })] })] }) : null] });
}
// Desktop defaults arrive with an English name, built in or exported with the
// card's name left untouched; show them in the panel's language.
const SHIPPED_CPU_NAMES = { board_average: "Average board", mid_point: "Mid point", safe_maximum: "Safe maximum" };
const cpuPresetName = (preset) => preset.default || SHIPPED_CPU_NAMES[preset.key] === preset.name ? { board_average: text.cpuPresetBoardAverage, mid_point: text.cpuPresetMidPoint, safe_maximum: text.cpuPresetSafeMaximum }[preset.key] ?? preset.name : preset.name;
// Monitoring › CPU: what a CPU run is doing while it runs, then the result on top.
// The player is not moved here; the run's progress is also in the CPU settings.
function cpuRunNotice(state, cpuRun) {
    const box = { alignItems: "center", background: tokens.colors.green_soft, border: `1px solid ${tokens.colors.green}`, borderRadius: 6, display: "flex", fontSize: 9, gap: 6, justifyContent: "space-between", marginBottom: 7, padding: "6px 8px" };
    if (cpuRun)
        return SP_JSX.jsxs("div", { role: "status", "aria-live": "polite", style: box, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.green, lineHeight: 1.35 }, children: text.cpuMonitorApplying.replace("{target}", String(cpuRun.target)) }), SP_JSX.jsxs("b", { style: { color: tokens.colors.green, whiteSpace: "nowrap" }, children: [cpuRun.elapsed, "s"] })] });
    const detected = state.cpu_detected_profile;
    if (!detected?.ready)
        return null;
    const active = state.cpu_active_profile ?? detected.active_profile;
    const frequency = active?.frequency ?? detected.frequency;
    const scale = active?.scale ?? detected.scale;
    return SP_JSX.jsxs("div", { style: box, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: text.cpuDetected }), SP_JSX.jsx("b", { style: { color: tokens.colors.green }, children: `${frequency} MHz · scale ${scale}` })] });
}
// Monitoring › CPU, as two cards instead of an eight-row list: what the CPU
// is doing now (clock, temperature, load, voltage) and what overclock it runs.
// The list mixed the sensor voltage and the overclock's estimated VID under
// the same label, and called the live average a "target".
function heatTone(celsius, normal = tokens.colors.green) {
    if (celsius == null)
        return tokens.colors.text;
    return celsius >= 85 ? tokens.colors.red : celsius >= 75 ? tokens.colors.amber : normal;
}
// Clock and temperature as headlines, a thin load bar, load and voltage under
// it: shared by Monitoring › CPU and › GPU so the two read alike.
function ChipOverview({ mhz, celsius, usage, millivolts }) {
    const accent = useAccent();
    const ghz = mhz != null ? (mhz / 1000).toFixed(2) : "—";
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, borderRadius: 6, marginBottom: 8, padding: "8px 10px" }, children: [SP_JSX.jsxs("div", { style: { alignItems: "flex-end", display: "flex", justifyContent: "space-between" }, children: [SP_JSX.jsxs("div", { children: [SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9 }, children: text.cpuNow }), SP_JSX.jsxs("div", { style: { fontSize: 18, fontWeight: 700 }, children: [ghz, " ", SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 10, fontWeight: 500 }, children: "GHz" })] })] }), SP_JSX.jsxs("div", { style: { textAlign: "right" }, children: [SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9 }, children: text.cpuTemperature }), SP_JSX.jsxs("div", { style: { color: heatTone(celsius, accent.focus), fontSize: 18, fontWeight: 700 }, children: [celsius != null ? celsius.toFixed(1) : "—", " ", SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 10, fontWeight: 500 }, children: "\u00B0C" })] })] })] }), SP_JSX.jsx("div", { style: { background: tokens.colors.panel, borderRadius: 2, height: 3, margin: "7px 0 5px", overflow: "hidden" }, children: SP_JSX.jsx("div", { style: { background: accent.focus, height: "100%", transition: "width .4s ease", width: `${Math.max(1, Math.min(100, usage ?? 0))}%` } }) }), SP_JSX.jsxs("div", { style: { color: tokens.colors.subtle, display: "flex", fontSize: 9, justifyContent: "space-between" }, children: [SP_JSX.jsxs("span", { children: [text.usage, " ", SP_JSX.jsx("b", { style: { color: tokens.colors.text }, children: usage != null ? `${usage}%` : "—" })] }), SP_JSX.jsxs("span", { children: [text.gpuVoltage, " ", SP_JSX.jsx("b", { style: { color: tokens.colors.text }, children: millivolts != null ? `${millivolts} mV` : "—" })] })] })] });
}
function CpuOverview({ state }) {
    return SP_JSX.jsx(ChipOverview, { mhz: state.cpu_frequency_mhz, celsius: state.cpu_temperature_c, usage: state.cpu_usage_percent, millivolts: state.cpu_voltage_mv });
}
// Rows of name and value on one panel: the overclock and GPU detail cards.
function DetailCard({ title, status, statusOn, rows, children }) {
    const accent = useAccent();
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, borderRadius: 6, marginBottom: 8, padding: "6px 10px 4px" }, children: [SP_JSX.jsxs("div", { style: { display: "flex", fontSize: 10, justifyContent: "space-between", padding: "2px 0 5px" }, children: [SP_JSX.jsx("b", { children: title }), status ? SP_JSX.jsx("span", { style: { color: statusOn ? accent.focus : tokens.colors.subtle, fontSize: 9 }, children: status }) : null] }), rows.map(([name, value]) => SP_JSX.jsxs("div", { style: { borderTop: `1px solid ${tokens.colors.border}`, display: "flex", fontSize: 10, gap: 8, justifyContent: "space-between", padding: "4px 0" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, whiteSpace: "nowrap" }, children: name }), SP_JSX.jsx("span", { style: { overflow: "hidden", textAlign: "right", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: value })] }, name)), children] });
}
function CpuOcCard({ state }) {
    const active = state.cpu_active_profile ?? state.cpu_detected_profile?.active_profile;
    const mode = !active ? "—" : active.mode === "manual" ? text.cpuManual : active.mode === "boot" ? text.cpuModeBoot : text.automatic;
    const rows = [
        [text.mode, mode],
        ["OC", active ? `${active.frequency} MHz` : "—"],
        [active?.mode === "manual" ? text.cpuScale : text.cpuEstimatedVid, !active ? "—" : active.mode === "manual" ? String(active.scale) : `${active.estimated_vid} mV`],
        // "persistable" only means it may be installed; the boot service decides.
        [text.cpuOnBoot, state.cpu_service_enabled === true ? text.enabled : text.disabled],
        [text.cpuThermalLimit, `${active?.temperature ?? state.cpu_tuning_temperature ?? "—"} °C`],
    ];
    return SP_JSX.jsx(DetailCard, { title: text.cpuOcTitle, status: active ? text.enabled : text.disabled, statusOn: Boolean(active), rows: rows });
}
// A missing or unavailable sensor gets one line instead of four empty rows.
function RailVrm({ state, label, tiles }) {
    if (state.vrm_display_present)
        return SP_JSX.jsx(MetricGrid, { tiles: tiles, status: state.vrm_waiting ? text.waitingForSample : undefined });
    return SP_JSX.jsxs("div", { style: { alignItems: "center", border: `1px dashed ${tokens.colors.border}`, borderRadius: 6, color: tokens.colors.subtle, display: "flex", fontSize: 9, gap: 6, justifyContent: "space-between", marginBottom: 10, padding: "6px 8px" }, children: [SP_JSX.jsx("b", { style: { color: tokens.colors.text, fontSize: 9, whiteSpace: "nowrap" }, children: label }), SP_JSX.jsx("span", { style: { textAlign: "right" }, children: text.vrmUnavailable })] });
}
// Async compute as one slim meter: share of time on the compute queues.
function AceMeter({ state }) {
    const accent = useAccent();
    const game = useRunningGame();
    const percent = state.ace_busy_percent;
    const available = Boolean(state.ace_available);
    const active = typeof percent === "number" && percent > 0;
    const who = active ? (game?.name || state.ace_process || "") : "";
    return SP_JSX.jsxs("div", { title: who || undefined, style: { alignItems: "center", background: tokens.colors.panel_alt, borderRadius: 6, display: "flex", fontSize: 9, gap: 8, marginBottom: 8, padding: "6px 10px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, whiteSpace: "nowrap" }, children: "Async compute" }), SP_JSX.jsx("div", { style: { background: tokens.colors.panel, borderRadius: 2, flex: 1, height: 3, overflow: "hidden" }, children: SP_JSX.jsx("div", { style: { background: accent.focus, height: "100%", transition: "width .4s ease", width: `${active ? Math.max(2, Math.min(100, percent ?? 0)) : 0}%` } }) }), SP_JSX.jsx("b", { style: { color: active ? accent.focus : tokens.colors.subtle, minWidth: 26, textAlign: "right" }, children: !available || percent == null ? "—" : `${percent}%` })] });
}
// How many hangs the kernel log shows this boot: a full reset is the one that
// loses the VRAM; without one, the ring timeouts and failed ring resets.
const resetCount = (resets) => resets ? (resets.full_resets || resets.ring_timeouts + resets.ring_resets_failed) : 0;
function resetsText(resets) {
    if (!resets)
        return "—";
    return resetCount(resets) ? resets.label : text.gpuResetsNone;
}
// Shown only after a hang, in the amber reserved for "needs attention".
function GpuResetNotice({ state }) {
    const resets = state.gpu_resets;
    const count = resetCount(resets);
    if (!resets || !count)
        return null;
    return SP_JSX.jsxs("div", { title: `${text.gpuResetsHint}\n${resets.label}`, style: { alignItems: "center", background: tokens.colors.amber_soft, borderRadius: 6, color: tokens.colors.amber, display: "flex", fontSize: 9, gap: 8, justifyContent: "space-between", marginBottom: 8, padding: "6px 10px" }, children: [SP_JSX.jsx("span", { children: text.gpuResets }), SP_JSX.jsx("b", { children: count })] });
}
function GpuDetails({ state }) {
    const accent = useAccent();
    const mhz = (value) => value != null ? `${value} MHz` : "—";
    const range = (pair) => pair ? `${pair[0]}–${pair[1]} MHz` : "—";
    const rows = [
        [text.governor, state.gpu_governor_label || "—"],
        [text.gpuActiveRange, range(state.gpu_range)],
        [text.gpuValidatedRange, range(state.gpu_allowed_range)],
        ["CU", state.cu_active_cus != null && state.cu_total_cus != null ? `${state.cu_active_cus} / ${state.cu_total_cus}` : "—"],
        [text.gpuMemoryClock, mhz(state.gpu_memory_clock_mhz)],
        [text.gpuSocClock, mhz(state.gpu_soc_clock_mhz)],
        [text.gpuFabricClock, mhz(state.gpu_fabric_clock_mhz)],
        ["PCIe", state.gpu_pcie_link || "—"],
        ["VBIOS", state.gpu_vbios_version || "—"],
        [text.gpuResets, resetsText(state.gpu_resets)],
    ];
    const mib = 1024 * 1024;
    return SP_JSX.jsx(DetailCard, { title: text.gpuDetails, rows: rows, children: SP_JSX.jsxs("div", { style: { borderTop: `1px solid ${tokens.colors.border}`, paddingTop: 6 }, children: [SP_JSX.jsx(UsageBar, { label: "VRAM", used: state.gpu_vram_used_mib != null ? state.gpu_vram_used_mib * mib : null, total: state.gpu_vram_total_mib != null ? state.gpu_vram_total_mib * mib : null, color: accent.focus }), SP_JSX.jsx(UsageBar, { label: "GTT", used: state.gpu_gtt_used_mib != null ? state.gpu_gtt_used_mib * mib : null, total: state.gpu_gtt_total_mib != null ? state.gpu_gtt_total_mib * mib : null, color: tokens.colors.cyan })] }) });
}
function GpuOverview({ state }) {
    return SP_JSX.jsx(ChipOverview, { mhz: state.gpu_core_mhz, celsius: state.gpu_temperature_c, usage: state.gpu_busy_percent, millivolts: state.gpu_voltage_mv });
}
// Monitoring › All: the fans as one card, a slim duty bar per channel.
function FanCard({ state }) {
    const options = state.fan_channel_options ?? [];
    const lead = options.find((option) => option.channel === 2) ?? options[0];
    const mode = typeof lead?.mode === "string" ? lead.mode : lead?.mode != null ? String(lead.mode) : "";
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, borderRadius: 6, marginBottom: 8, padding: "6px 10px 6px" }, children: [SP_JSX.jsxs("div", { style: { display: "flex", fontSize: 10, justifyContent: "space-between", padding: "2px 0 5px" }, children: [SP_JSX.jsx("b", { children: text.fans }), mode ? SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 9 }, children: mode }) : null] }), fanChannels.map((channel) => {
                const option = options.find((item) => item.channel === channel);
                const available = Boolean(option?.available);
                const percent = available ? option?.percent ?? null : null;
                return SP_JSX.jsxs("div", { style: { borderTop: `1px solid ${tokens.colors.border}`, opacity: available ? 1 : .45, padding: "5px 0" }, children: [SP_JSX.jsxs("div", { style: { display: "flex", fontSize: 10, justifyContent: "space-between", marginBottom: 3 }, children: [SP_JSX.jsxs("span", { style: { color: tokens.colors.subtle }, children: [fanTitle(channel, option), " \u00B7 ", fanModeText(option)] }), SP_JSX.jsx("span", { style: { color: fanFault(option) ? tokens.colors.red : undefined }, children: !available ? text.unavailable : fanFault(option) || `${percent ?? "—"}%${option?.rpm_observed && option.rpm != null ? ` · ${option.rpm} RPM` : ""}` })] }), SP_JSX.jsx("div", { style: { background: tokens.colors.panel, borderRadius: 2, height: 3, overflow: "hidden" }, children: SP_JSX.jsx("div", { style: { background: tokens.colors.cyan, height: "100%", transition: "width .4s ease", width: `${Math.max(0, Math.min(100, percent ?? 0))}%` } }) })] }, channel);
            })] });
}
// Board temperatures as rows, each coloured by heat like the CPU/GPU headlines.
function BoardCard({ state }) {
    const accent = useAccent();
    const rows = [
        [text.board, state.board_temperature_c],
        ["M.2", state.nvme_temperature_c],
        ["M.2 hotspot", state.nvme_hotspot_temperature_c],
        ["VRM MOS", state.vrm_mos_temperature_c],
    ];
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, borderRadius: 6, marginBottom: 8, padding: "6px 10px 4px" }, children: [SP_JSX.jsx("div", { style: { fontSize: 10, padding: "2px 0 5px" }, children: SP_JSX.jsx("b", { children: text.board }) }), rows.map(([name, celsius]) => SP_JSX.jsxs("div", { style: { borderTop: `1px solid ${tokens.colors.border}`, display: "flex", fontSize: 10, justifyContent: "space-between", padding: "4px 0" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: name }), SP_JSX.jsx("span", { style: { color: celsius != null ? heatTone(celsius, accent.focus) : tokens.colors.subtle }, children: celsius != null ? `${celsius.toFixed(1)} °C` : "—" })] }, name))] });
}
function MonitorTab({ state, cpuRun }) {
    const accent = ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const [section, setSection] = SP_REACT.useState("cpu");
    const fanOptions = state.fan_channel_options ?? [];
    fanOptions.find((option) => option.channel === 2) ?? fanOptions[0];
    // Built once and reused by both each module's own tab and the "All" tab,
    // so the two views can never drift into showing different numbers for the
    // same sensor.
    const cpuVrmTiles = [
        { label: "VRM CPU · TEMP", value: state.vrm_cpu_temperature_c != null ? `${state.vrm_cpu_temperature_c.toFixed(1)} °C` : "—" },
        { label: `VRM CPU · ${text.gpuVoltage.toUpperCase()}`, value: state.vrm_cpu_voltage_v != null ? `${state.vrm_cpu_voltage_v.toFixed(2)} V` : "—" },
        { label: "VRM CPU · A", value: state.vrm_cpu_current_a != null ? `${state.vrm_cpu_current_a.toFixed(2)} A` : "—" },
        { label: "VRM CPU · W", value: state.vrm_cpu_power_w != null ? `${state.vrm_cpu_power_w.toFixed(1)} W` : "—" },
    ];
    const gpuVrmTiles = [
        { label: "VRM GPU · TEMP", value: state.vrm_gpu_temperature_c != null ? `${state.vrm_gpu_temperature_c.toFixed(1)} °C` : "—" },
        { label: `VRM GPU · ${text.gpuVoltage.toUpperCase()}`, value: state.vrm_gpu_voltage_v != null ? `${state.vrm_gpu_voltage_v.toFixed(2)} V` : "—" },
        { label: "VRM GPU · A", value: state.vrm_gpu_current_a != null ? `${state.vrm_gpu_current_a.toFixed(2)} A` : "—" },
        { label: "VRM GPU · W", value: state.vrm_gpu_power_w != null ? `${state.vrm_gpu_power_w.toFixed(1)} W` : "—" },
    ];
    // Board/M.2/VRM MOS: general system sensors, not fan controls. They live
    // only in the "All" tab now, alongside every other module's sensors, so a
    // single screenshot there covers the whole board instead of one per tab.
    const powerTiles = [
        { label: text.inputVoltage.toUpperCase(), value: state.vrm_input_voltage_v != null ? `${state.vrm_input_voltage_v.toFixed(2)} V` : "—" },
        { label: text.totalPower.toUpperCase(), value: state.vrm_total_power_w != null ? `${state.vrm_total_power_w.toFixed(1)} W` : "—" },
    ];
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(SubNav, { value: section, onChange: setSection, items: [
                    { key: "cpu", label: "CPU", icon: SP_JSX.jsx(LuCpu, { strokeWidth: NAV_STROKE }), color: accent.focus, colorSoft: accent.focus_soft },
                    { key: "gpu", label: "GPU", icon: SP_JSX.jsx(LuMicrochip, { strokeWidth: NAV_STROKE }), color: accent.focus, colorSoft: accent.focus_soft },
                    { key: "all", label: text.allSensors, icon: SP_JSX.jsx(LuLayoutGrid, { strokeWidth: NAV_STROKE }), color: accent.focus, colorSoft: accent.focus_soft },
                ] }), section === "cpu" ? SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", children: [cpuRunNotice(state, cpuRun), SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(CpuOverview, { state: state }), SP_JSX.jsx(CpuOcCard, { state: state })] }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(CoreGrid, { cores: state.cpu_cores ?? [], slots: state.cpu_physical_slots }) }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(RailVrm, { state: state, label: "VRM CPU", tiles: cpuVrmTiles }) }), SP_JSX.jsx(ScrollStop, { end: true })] }) : null, section === "gpu" ? SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", children: [SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(GpuOverview, { state: state }), SP_JSX.jsx(AceMeter, { state: state }), SP_JSX.jsx(GpuResetNotice, { state: state })] }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(GpuDetails, { state: state }) }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(RailVrm, { state: state, label: "VRM GPU", tiles: gpuVrmTiles }) }), SP_JSX.jsx(Gddr6Panel, { state: state }), SP_JSX.jsx(ScrollStop, { end: true })] }) : null, section === "all" ? SP_JSX.jsx("section", { children: SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", children: [SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { kind: "cpu", title: "CPU" }), SP_JSX.jsx(CpuOverview, { state: state }), SP_JSX.jsx(CpuOcCard, { state: state })] }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(CoreGrid, { cores: state.cpu_cores ?? [], slots: state.cpu_physical_slots }) }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(RailVrm, { state: state, label: "VRM CPU", tiles: cpuVrmTiles }) }), SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { kind: "gpu", title: "GPU" }), SP_JSX.jsx(GpuOverview, { state: state }), SP_JSX.jsx(AceMeter, { state: state }), SP_JSX.jsx(GpuResetNotice, { state: state })] }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(GpuDetails, { state: state }) }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(RailVrm, { state: state, label: "VRM GPU", tiles: gpuVrmTiles }) }), SP_JSX.jsx(Gddr6Panel, { state: state }), SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { kind: "fan", title: text.fan }), SP_JSX.jsx(FanCard, { state: state })] }), SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(BoardCard, { state: state }) }), SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { kind: "power", title: text.power }), SP_JSX.jsx(RailVrm, { state: state, label: "VRM", tiles: powerTiles })] }), SP_JSX.jsx(ScrollStop, { end: true })] }) }) : null] });
}
function GpuMemoryLimit({ ttm, error, busy, execute, onState }) {
    const pageSize = ttm?.page_size ?? 4096;
    const managedChoice = ttm?.managed ? String(ttmGib(ttm.managed_pages, pageSize) ?? "") : null;
    // "Kernel default" is only a choice when there is something of ours to take off.
    const restorable = Boolean(ttm?.managed || ttm?.legacy_pages != null);
    const choices = SP_REACT.useMemo(() => [...(restorable ? ["default"] : []), ...(ttm?.presets_gib ?? []).map(String)], [restorable, ttm?.presets_gib]);
    // The choice is kept by value, not by position: "Kernel default" appears and
    // disappears from the front of the list as the limit is set and restored.
    const [selected, setSelected] = SP_REACT.useState(null);
    const choice = selected != null && choices.includes(selected)
        ? selected
        : managedChoice && choices.includes(managedChoice) ? managedChoice : choices[0] ?? null;
    const choiceIndex = choice == null ? 0 : choices.indexOf(choice);
    const choiceLabel = (value) => value == null ? "—" : value === "default" ? text.ttmKernelDefault : `${value} GiB`;
    // amdgpu.gttsize would make a new limit do nothing: only taking ours off is allowed.
    const blockedByGttsize = ttm?.gtt_override != null && choice !== "default";
    const unchanged = choice == null || blockedByGttsize
        || (choice === "default" ? !restorable : choice === managedChoice && ttm?.legacy_pages == null);
    const note = (body, key) => SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 9, lineHeight: 1.4, margin: "0 2px 6px" }, children: body }, key);
    const confirm = () => {
        if (choice == null)
            return;
        DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.ttmApply, strDescription: `${choiceLabel(choice)}. ${text.ttmApplyDescription} ${text.vramRebootRequired}`, strOKButtonText: text.ttmApply, onOK: () => {
                void execute(text.ttmTitle, async () => {
                    const reply = await applyTtmLimit(choice);
                    if (reply.ok !== false && reply.ttm)
                        onState(reply.ttm);
                    return reply;
                });
            } }));
    };
    if (!ttm)
        return error ? note(error, "error") : SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, margin: "0 2px 6px" }, children: text.ttmReading });
    const nextBoot = ttm.configured_pages != null
        ? `${formatBytes(ttm.configured_pages * pageSize)}${ttm.managed ? "" : ` · ${text.ttmSetElsewhereShort}`}`
        : text.ttmKernelDefault;
    const notes = [];
    if (!ttm.supported) {
        notes.push(note(ttm.reason || text.ttmUnavailable, "reason"));
        const manual = Object.entries(ttm.manual_arguments ?? {});
        if (manual.length && ttm.backend === "unsupported" && !/steamos/i.test(ttm.reason)) {
            notes.push(SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontFamily: "monospace", fontSize: 9, lineHeight: 1.5, margin: "0 2px 6px" }, children: manual.map(([gib, argument]) => SP_JSX.jsxs("div", { children: [gib, " GiB \u00B7 ", argument] }, gib)) }, "manual"));
        }
    }
    if (ttm.gtt_override != null)
        notes.push(note(text.ttmGttOverride.replace("{value}", String(ttm.gtt_override)), "override"));
    if (ttm.external)
        notes.push(note(text.ttmSetElsewhere, "external"));
    if (ttm.legacy_pages != null)
        notes.push(note(text.ttmLegacy, "legacy"));
    if (ttm.next_boot_ram_bytes != null)
        notes.push(note(text.ttmVramPending.replace("{size}", formatBytes(ttm.next_boot_ram_bytes)), "vram"));
    // Somebody else's limit is reported, never replaced; amdgpu.gttsize would make a new one do nothing.
    const canChoose = ttm.supported && choices.length > 0 && !(ttm.external && !ttm.managed);
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.4, margin: "0 2px 6px" }, children: text.ttmHelp }), SP_JSX.jsx(StatusRow, { label: text.ttmNow, active: null, value: formatBytes(ttm.gtt_total_bytes) }), SP_JSX.jsx(StatusRow, { label: text.ttmNextBoot, active: null, value: nextBoot }), ttm.reboot_required ? SP_JSX.jsxs("div", { style: { alignItems: "center", background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, display: "flex", fontSize: 9, gap: 6, justifyContent: "space-between", marginBottom: 6, padding: "6px 8px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: text.vramPending }), SP_JSX.jsx("b", { style: { color: tokens.colors.amber }, children: text.vramRebootRequired })] }) : null, notes, canChoose ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(CompactSlider, { label: text.ttmTitle, value: choiceIndex, suffix: "", min: 0, max: choices.length - 1, step: 1, disabled: busy || choices.length < 2, onChange: (at) => setSelected(choices[at] ?? null), formatValue: () => choiceLabel(choice) }), SP_JSX.jsx("div", { style: { marginTop: 6, marginBottom: 10 }, children: SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.ttmApply, primary: true, disabled: busy || unchanged, onActivate: confirm }) }) })] }) : null] });
}
function MemoryTab({ state, busy, execute }) {
    const vram = state.vram;
    // Read when the tab opens and after every change: it can ask rpm-ostree,
    // so it is not part of the regular status poll.
    const [ttm, setTtm] = SP_REACT.useState(null);
    const [ttmError, setTtmError] = SP_REACT.useState(null);
    const loadTtm = SP_REACT.useCallback(async () => {
        try {
            const reply = await getTtmState();
            if (reply.ok === false || !reply.ttm) {
                setTtmError(failureLine(reply));
                return;
            }
            setTtmError(null);
            setTtm(reply.ttm);
        }
        catch (error) {
            setTtmError(failureLine(failed(error)));
        }
    }, []);
    // Once on mount, and again when the VRAM size changes: a new size changes how
    // much memory the next boot has left for the limit. One read, not two.
    const vramSizeKey = vram?.uma_size_mb ?? null;
    SP_REACT.useEffect(() => { void loadTtm(); }, [loadTtm, vramSizeKey]);
    const vramPresets = state.contract?.vram?.presets?.length ? state.contract.vram.presets : VRAM_PRESETS_FALLBACK;
    const vramSupported = Boolean(vram?.supported);
    // An index into vramPresets, not the megabyte value itself: this drives a
    // SliderField, the same discrete-step control CPU/fan already use in this
    // panel. A native Dropdown was tried first and dropped -- opening its
    // context menu inside the Quick Access Menu unmounted this whole panel, so
    // picking a size silently threw the player back to the Board/GPU tab.
    const [vramIndex, setVramIndex] = SP_REACT.useState(0);
    const vramInitialized = SP_REACT.useRef(false);
    SP_REACT.useEffect(() => {
        if (vramInitialized.current || vram?.uma_size_mb == null)
            return;
        const matched = vramPresets.indexOf(vram.uma_size_mb);
        if (matched >= 0)
            setVramIndex(matched);
        vramInitialized.current = true;
        // vramPresets only changes shape once, right after the first status()
        // reply -- excluding it keeps this effect from re-snapping the slider
        // back onto the current size while the player is still dragging it.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [vram?.uma_size_mb]);
    const vramTarget = vramPresets[Math.min(vramIndex, vramPresets.length - 1)] ?? vramPresets[0];
    const vramUnchanged = vram?.uma_size_mb != null && vramTarget === vram.uma_size_mb;
    // Persisted, not a plain ref: a ref is lost the instant the player leaves
    // this tab (it remounts every time), which is exactly what made the
    // pending-reboot notice disappear right after a successful apply. This
    // record is written the moment the player confirms and cleared once
    // vram.boot_id shows a real reboot happened -- see loadVramPending().
    const [vramPending, setVramPending] = SP_REACT.useState(() => loadVramPending());
    SP_REACT.useEffect(() => {
        if (!vramPending || !vram?.boot_id)
            return;
        if (vramPending.bootId !== vram.boot_id) {
            saveVramPending(null);
            setVramPending(null);
        }
    }, [vramPending, vram?.boot_id]);
    // The helper compares CMOS with what the firmware booted with, so a size
    // written from the desktop shows up here too; the local record covers an
    // older helper that does not report it.
    const helperPending = Boolean(vram?.reboot_pending);
    const vramRebootPending = helperPending || Boolean(vramPending && vram?.boot_id === vramPending.bootId && vram?.uma_size_mb === vramPending.mb);
    const pendingSize = helperPending && vram?.uma_size_mb != null ? vram.uma_size_mb : vramPending?.mb ?? vramTarget;
    // A limit already set for the next boot that this VRAM size would no longer leave room for.
    const ttmBytes = ttm?.configured_pages != null ? ttm.configured_pages * (ttm.page_size ?? 4096) : null;
    const activeVramBytes = vram?.active_mb != null ? vram.active_mb * 1024 * 1024 : null;
    const ramAfterVram = ttm?.physical_ram_bytes != null && activeVramBytes != null
        ? ttm.physical_ram_bytes + activeVramBytes - vramTarget * 1024 * 1024 : null;
    const vramTtmConflict = ttmBytes != null && ramAfterVram != null && ttmBytes > ramAfterVram;
    const confirmVram = () => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.vramApply, strDescription: `${vramSizeLabel(vramTarget)}. ${text.vramApplyDescription} ${text.vramRebootRequired}${vramTtmConflict ? ` ${text.vramTtmConflict.replace("{limit}", formatBytes(ttmBytes)).replace("{size}", formatBytes(ramAfterVram))}` : ""}`, strOKButtonText: text.vramApply, onOK: () => {
            if (vram?.boot_id) {
                const record = { mb: vramTarget, bootId: vram.boot_id };
                saveVramPending(record);
                setVramPending(record);
            }
            void execute("BC250 VRAM", () => applyVramSize(vramTarget));
        } }));
    const ramTotal = state.memory_ram_total_bytes ?? null;
    const ramAvailable = state.memory_ram_available_bytes ?? null;
    const ramUsed = ramTotal != null && ramAvailable != null ? Math.max(0, ramTotal - ramAvailable) : null;
    const swapTotal = state.memory_swap_total_bytes ?? null;
    const swapFree = state.memory_swap_free_bytes ?? null;
    const swapUsed = swapTotal != null && swapFree != null ? Math.max(0, swapTotal - swapFree) : null;
    const swapActive = swapTotal != null && swapTotal > 0;
    const storageUsed = state.storage_used_bytes ?? null;
    const storageTotal = state.storage_total_bytes ?? null;
    const gpuVramKnown = typeof state.gpu_vram_used_mib === "number" && typeof state.gpu_vram_total_mib === "number";
    const gpuGttKnown = typeof state.gpu_gtt_used_mib === "number" && typeof state.gpu_gtt_total_mib === "number";
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "memory", title: text.memory }), SP_JSX.jsx(UsageBar, { label: "RAM", used: ramUsed, total: ramTotal, color: tokens.colors.green }), SP_JSX.jsx(UsageBar, { label: "SWAP", used: swapActive ? swapUsed : 0, total: swapActive ? swapTotal : 0, color: tokens.colors.amber }), SP_JSX.jsx(UsageBar, { label: text.storage.toUpperCase(), used: storageUsed, total: storageTotal, color: tokens.colors.blue })] }), SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "memory", title: text.vramPartition }), !vramSupported
                        ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 10, lineHeight: 1.4, margin: "0 2px 6px" }, children: vram?.reason || text.vramUnavailable })
                        : SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(StatusRow, { label: text.vramCurrentSize, active: null, value: vram?.active_mb != null ? vramSizeLabel(vram.active_mb) : vram?.uma_size_mb != null ? vramSizeLabel(vram.uma_size_mb) : "—" }), vramRebootPending ? SP_JSX.jsxs("div", { style: { alignItems: "center", background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, display: "flex", fontSize: 9, gap: 6, justifyContent: "space-between", marginBottom: 6, padding: "6px 8px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: text.vramPending }), SP_JSX.jsxs("b", { style: { color: tokens.colors.amber }, children: [vramSizeLabel(pendingSize), " \u00B7 ", text.vramRebootRequired] })] }) : null, SP_JSX.jsx(CompactSlider, { label: text.vramPartition, value: vramIndex, suffix: "", min: 0, max: vramPresets.length - 1, step: 1, disabled: busy, onChange: setVramIndex, formatValue: () => vramSizeLabel(vramTarget) }), SP_JSX.jsx("div", { style: { marginTop: 6, marginBottom: 10 }, children: SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.vramApply, primary: true, disabled: busy || vramUnchanged, onActivate: confirmVram }) }) }), SP_JSX.jsx(MetricGrid, { tiles: [
                                        { label: "VRAM", value: gpuVramKnown ? `${formatBytes((state.gpu_vram_used_mib ?? 0) * 1024 * 1024)} / ${formatBytes((state.gpu_vram_total_mib ?? 0) * 1024 * 1024)}` : "—" },
                                        { label: "GTT", value: gpuGttKnown ? `${formatBytes((state.gpu_gtt_used_mib ?? 0) * 1024 * 1024)} / ${formatBytes((state.gpu_gtt_total_mib ?? 0) * 1024 * 1024)}` : "—" },
                                        { label: "MCLK", value: state.gpu_memory_clock_mhz != null ? `${state.gpu_memory_clock_mhz} MHz` : "—" },
                                        { label: text.ttmLimit.toUpperCase(), value: state.memory_ttm_limit_bytes != null ? formatBytes(state.memory_ttm_limit_bytes) : "—" },
                                    ] })] })] }), SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "memory", title: text.ttmTitle }), SP_JSX.jsx(GpuMemoryLimit, { ttm: ttm, error: ttmError, busy: busy, execute: execute, onState: (next) => { setTtm(next); setTtmError(null); } })] })] });
}
// Decky unmounts this panel every time Quick Access closes -- a confirmation
// modal is enough -- so which tab and board section the player was on lives
// here, outside React, and survives the remount.
let rememberedTab = "board";
let rememberedSection = "gpu";
function Content() {
    const [state, setState] = SP_REACT.useState({});
    const [settings, setSettingsState] = SP_REACT.useState(() => loadSettings());
    const setSettings = SP_REACT.useCallback((next) => { setSettingsState(next); saveSettings(next); }, []);
    const accent = ACCENT_SWATCHES[settings.accent];
    const [activeTab, setActiveTabState] = SP_REACT.useState(() => rememberedTab);
    const setActiveTab = SP_REACT.useCallback((tab) => { rememberedTab = tab; setActiveTabState(tab); }, []);
    const topRef = SP_REACT.useRef(null);
    const [boardSection, setBoardSectionState] = SP_REACT.useState(() => rememberedSection);
    const setBoardSection = SP_REACT.useCallback((section) => { rememberedSection = section; setBoardSectionState(section); }, []);
    const [loaded, setLoaded] = SP_REACT.useState(false);
    const [busyLocal, setBusy] = SP_REACT.useState(false);
    // An operation this mounted panel did not start (it began before a
    // remount) still blocks every control until the backend reports it done.
    const busy = busyLocal || Boolean(state.operation_in_progress);
    const [stale, setStale] = SP_REACT.useState(false);
    const [feedback, setFeedback] = SP_REACT.useState(null);
    // Why the last refresh failed, so "stale" can say which code it is.
    const [staleFailure, setStaleFailure] = SP_REACT.useState(null);
    const [highOpen, setHighOpen] = SP_REACT.useState(true);
    const [highSelection, setHighSelection] = SP_REACT.useState(0);
    const [cuDraft, setCuDraft] = SP_REACT.useState(masksFromTarget(24));
    const [cuConflict, setCuConflict] = SP_REACT.useState(false);
    const [fanOpen, setFanOpen] = SP_REACT.useState(false);
    const [fanChannel, setFanChannel] = SP_REACT.useState(2);
    const [fanDuty, setFanDuty] = SP_REACT.useState(50);
    const [cpuFrequency, setCpuFrequency] = SP_REACT.useState(3100);
    const [cpuVid, setCpuVid] = SP_REACT.useState(1150);
    const [cpuTemperature, setCpuTemperature] = SP_REACT.useState(90);
    const [cpuScale, setCpuScale] = SP_REACT.useState(-30);
    const [cpuManual, setCpuManual] = SP_REACT.useState(false);
    const [cpuError, setCpuError] = SP_REACT.useState(null);
    const [cpuOperation, setCpuOperation] = SP_REACT.useState(null);
    // A CPU run started before a remount: show its progress again.
    const running = state.operation_in_progress;
    SP_REACT.useEffect(() => {
        if (busyRef.current)
            return;
        if (running && (running.action === "cpu-detect" || running.action === "cpu-scale")) {
            setCpuOperation((current) => current ?? { target: Number(running.arguments?.[0]) || 0, manual: running.action === "cpu-scale", startedAt: running.started_at });
        }
        else {
            setCpuOperation(null);
        }
    }, [running?.action, running?.started_at]);
    const [cpuElapsed, setCpuElapsed] = SP_REACT.useState(0);
    const busyRef = SP_REACT.useRef(false);
    const refreshing = SP_REACT.useRef(false);
    const cpuTelemetryRefreshing = SP_REACT.useRef(false);
    const monitorSensorsRefreshing = SP_REACT.useRef(false);
    const gddr6Refreshing = SP_REACT.useRef(false);
    const lastVrmSample = SP_REACT.useRef(null);
    const lastGddr6Sample = SP_REACT.useRef(null);
    const dirty = SP_REACT.useRef({ cu: false, fan: false, gpu: false, cpu: false });
    const selectionRef = SP_REACT.useRef({ fan: 2 });
    SP_REACT.useEffect(() => { selectionRef.current.fan = fanChannel; }, [fanChannel]);
    const refresh = SP_REACT.useCallback(async (reason = "initial") => {
        if (refreshing.current || (reason === "poll" && busyRef.current))
            return;
        refreshing.current = true;
        try {
            const result = await withTimeout(getStatus(), STATUS_TIMEOUT_MS);
            if (result.ok === false) {
                setLoaded(true);
                setStale(true);
                setStaleFailure(result);
                if (reason === "initial")
                    setFeedback(result);
                return;
            }
            // A merge, not a replace: status() no longer carries cpu_cores,
            // cpu_usage_percent or vrm_* (moved to monitor_snapshot() so a long
            // operation can't freeze them — see sampleMonitorSensors). Replacing
            // the whole state object here wiped those fields out again every 5 s,
            // which is exactly what made the CPU core grid blink in and out.
            // gpu_busy_percent is the one passive sensor both calls report: status() has
            // only the kernel's counter (absent on most kernels) while monitor_snapshot()
            // fills it in from the clients' engine time, so a null here must not wipe it.
            setState((current) => ({ ...current, ...result, gpu_busy_percent: result.gpu_busy_percent ?? current.gpu_busy_percent }));
            setLoaded(true);
            setStale(false);
            setStaleFailure(null);
            if (validMasks(result.cu_masks))
                setCuDraft((existing) => { if (dirty.current.cu && reason !== "after") {
                    if (!sameMasks(existing, result.cu_masks))
                        setCuConflict(true);
                    return existing;
                } dirty.current.cu = false; setCuConflict(false); return result.cu_masks.slice(); });
            const points = result.gpu_safe_point_ceilings ?? [];
            if (!dirty.current.gpu || reason === "after") {
                // A high point is orange only after Cyan has verified it as the live
                // range. Do not preselect the first TOML point while Benchmark (or
                // another <=2000 MHz profile) is active: that made a controller focus
                // ring look like a second selected frequency.
                const liveHigh = result.gpu_range?.[0] === 1000 && (result.gpu_range?.[1] ?? 0) > 2000
                    ? result.gpu_range[1]
                    : 0;
                setHighSelection(points.some((point) => point.frequency === liveHigh) ? liveHigh : 0);
                dirty.current.gpu = false;
            }
            // Bounds from the payload, never from a copy kept here. Clamping a
            // saved profile against the wrong floor is not a display problem: the
            // clamped value is what the panel then re-applies, so a Desktop profile
            // saved at 3200 MHz used to come back as an unrequested 3500.
            const cpuLimits = result.contract?.cpu;
            const lowFreq = cpuLimits?.frequency_range?.[0] ?? 3100;
            const highFreq = cpuLimits?.frequency_range?.[1] ?? 4200;
            const freqStep = cpuLimits?.frequency_step ?? 50;
            const lowVid = cpuLimits?.vid_range?.[0] ?? 950;
            const highVid = cpuLimits?.vid_range?.[1] ?? 1325;
            const lowScale = cpuLimits?.scale_range?.[0] ?? -50;
            const highScale = cpuLimits?.scale_range?.[1] ?? 0;
            const lowFan = result.contract?.fan?.percent_range?.[0] ?? 20;
            const highFan = result.contract?.fan?.percent_range?.[1] ?? 100;
            const fan = result.fan_channel_options?.find((option) => option.channel === selectionRef.current.fan);
            const duty = fan?.percent;
            if (duty != null && (!dirty.current.fan || reason === "after")) {
                setFanDuty(Math.max(lowFan, Math.min(highFan, duty)));
                dirty.current.fan = false;
            }
            if (!dirty.current.cpu && result.cpu_detected_profile?.ready) {
                const active = result.cpu_active_profile ?? result.cpu_detected_profile.active_profile;
                const selectedFrequency = active?.mode === "manual" ? active.frequency : result.cpu_detected_profile.requested_frequency;
                setCpuFrequency(Math.max(lowFreq, Math.min(highFreq, selectedFrequency)));
                setCpuVid(Math.max(lowVid, Math.min(highVid, result.cpu_detected_profile.requested_vid)));
                setCpuTemperature(result.cpu_detected_profile.requested_temperature);
                setCpuScale(Math.max(lowScale, Math.min(highScale, active?.scale ?? result.cpu_detected_profile.scale)));
                setCpuManual(active?.mode === "manual");
            }
            else if (!dirty.current.cpu && result.cpu_saved_profile) {
                setCpuFrequency(Math.max(lowFreq, Math.min(highFreq, Math.round(result.cpu_saved_profile.frequency / freqStep) * freqStep)));
                setCpuScale(Math.max(lowScale, Math.min(highScale, result.cpu_saved_profile.scale)));
                setCpuTemperature(result.cpu_saved_profile.temperature);
            }
        }
        catch (error) {
            const failure = failed(error);
            if (reason === "initial")
                setLoaded(true);
            setStale(true);
            setStaleFailure(failure);
            if (reason === "initial")
                setFeedback(failure);
        }
        finally {
            refreshing.current = false;
        }
    }, []);
    SP_REACT.useEffect(() => { void refresh("initial"); const timer = globalThis.setInterval(() => void refresh("poll"), 5000); return () => globalThis.clearInterval(timer); }, [refresh]);
    const sampleCpuTelemetry = SP_REACT.useCallback(async () => {
        if (cpuTelemetryRefreshing.current)
            return;
        cpuTelemetryRefreshing.current = true;
        try {
            const result = await getCpuTelemetry();
            if (result.ok !== false)
                setState((current) => ({
                    ...current,
                    ...(typeof result.cpu_frequency_mhz === "number" ? { cpu_frequency_mhz: result.cpu_frequency_mhz } : {}),
                    ...(typeof result.cpu_temperature_c === "number" ? { cpu_temperature_c: result.cpu_temperature_c } : {}),
                    ...(typeof result.cpu_tuning_ready === "boolean" ? { cpu_tuning_ready: result.cpu_tuning_ready } : {}),
                    ...(typeof result.cpu_tuning_temperature === "number" ? { cpu_tuning_temperature: result.cpu_tuning_temperature } : {}),
                    ...(typeof result.observed_at === "number" ? { observed_at: result.observed_at } : {}),
                }));
        }
        catch {
            // A missed read-only sample is passive: the next sample retries and an
            // explicit OC result remains the authoritative success/failure signal.
        }
        finally {
            cpuTelemetryRefreshing.current = false;
        }
    }, []);
    SP_REACT.useEffect(() => {
        if (!cpuOperation)
            setCpuElapsed(0);
        const tick = () => {
            if (cpuOperation)
                setCpuElapsed(Math.max(0, Math.floor((Date.now() - cpuOperation.startedAt) / 1000)));
        };
        void sampleCpuTelemetry();
        if (cpuOperation)
            tick();
        const telemetryTimer = globalThis.setInterval(() => void sampleCpuTelemetry(), cpuOperation ? 1000 : 3000);
        const elapsedTimer = cpuOperation ? globalThis.setInterval(tick, 1000) : undefined;
        return () => { globalThis.clearInterval(telemetryTimer); if (elapsedTimer !== undefined)
            globalThis.clearInterval(elapsedTimer); };
    }, [cpuOperation, sampleCpuTelemetry]);
    const sampleMonitorSensors = SP_REACT.useCallback(async () => {
        if (monitorSensorsRefreshing.current)
            return;
        monitorSensorsRefreshing.current = true;
        let fields = {};
        try {
            const { ok, protocol: _protocol, error: _error, error_code: _code, diagnosis: _diagnosis, ...snapshot } = await getMonitorSnapshot();
            if (ok !== false)
                fields = snapshot;
        }
        catch {
            // Same trade-off as sampleCpuTelemetry: a missed passive sample just
            // retries in 5 s, so it fails silently rather than surfacing a toast.
        }
        finally {
            monitorSensorsRefreshing.current = false;
        }
        if (fields.vrm_available)
            lastVrmSample.current = rememberSensorSample(VRM_VALUES, fields);
        const readings = displaySensorSample(VRM_VALUES, lastVrmSample.current);
        setState((current) => {
            const present = Boolean(current.vrm_display_present || fields.vrm_available || fields.vrm_driver_present);
            return { ...current, ...fields, ...readings, vrm_display_present: present, vrm_waiting: present && !fields.vrm_available };
        });
    }, []);
    // Independent of busy/cpuOperation on purpose: this is what keeps
    // Monitorización and Memoria y Video alive while a long board operation
    // (e.g. a ~920 s cpu-detect) holds status()'s own helper lock. Without
    // this, both tabs simply froze on stale "—" values for that whole time.
    SP_REACT.useEffect(() => {
        void sampleMonitorSensors();
        const timer = globalThis.setInterval(() => void sampleMonitorSensors(), settings.refreshIntervalMs);
        return () => globalThis.clearInterval(timer);
    }, [sampleMonitorSensors, settings.refreshIntervalMs]);
    // Everything on screen predates a suspend, and the timers above only fire
    // again on their next tick: flag it stale and read the board now.
    SP_REACT.useEffect(() => {
        const registration = globalThis.SteamClient?.System?.RegisterForOnResumeFromSuspend?.(() => {
            setStale(true);
            void refresh("poll");
            void sampleMonitorSensors();
        });
        return () => { registration?.unregister?.(); };
    }, [refresh, sampleMonitorSensors]);
    const [gddr6Now, setGddr6Now] = SP_REACT.useState(() => Date.now());
    const gddr6Live = gddr6Now < gddr6LiveUntil;
    // A CPU run holds the SMU: the session waits instead of queuing behind it.
    const gddr6Paused = Boolean(cpuOperation) || Boolean(state.operation_in_progress && String(state.operation_in_progress.action).startsWith("cpu-"));
    const setGddr6Live = SP_REACT.useCallback((on) => {
        gddr6LiveUntil = on ? Date.now() + GDDR6_SESSION_MS : 0;
        lastGddr6Sample.current = null;
        setState((current) => ({
            ...current, ...displaySensorSample(MEMORY_VALUES, null), gddr6_display_present: false, gddr6_waiting: false,
        }));
        setGddr6Now(Date.now());
    }, []);
    SP_REACT.useEffect(() => {
        if (!gddr6Live)
            return;
        const timer = globalThis.setInterval(() => setGddr6Now(Date.now()), 15000);
        return () => globalThis.clearInterval(timer);
    }, [gddr6Live]);
    const gddr6Session = SP_REACT.useMemo(() => ({ live: gddr6Live, minutesLeft: Math.max(1, Math.ceil((gddr6LiveUntil - gddr6Now) / 60000)), setLive: setGddr6Live, merge: (fields) => setState((current) => ({ ...current, ...fields })) }), [gddr6Live, gddr6Now, setGddr6Live]);
    const sampleGddr6 = SP_REACT.useCallback(async () => {
        if (gddr6Refreshing.current)
            return;
        gddr6Refreshing.current = true;
        const session = gddr6LiveUntil;
        let fields = {};
        try {
            const { ok, protocol: _protocol, error: _error, error_code: _code, diagnosis: _diagnosis, ...snapshot } = await getGddr6Sensors();
            if (ok !== false)
                fields = snapshot;
        }
        catch {
            // Same trade-off as sampleMonitorSensors: a missed passive sample just
            // retries on the next tick.
        }
        finally {
            gddr6Refreshing.current = false;
        }
        if (session !== gddr6LiveUntil || Date.now() >= session)
            return;
        const available = Boolean(fields.gddr6_available && fields.gddr6_chips?.length);
        if (available)
            lastGddr6Sample.current = rememberSensorSample(MEMORY_VALUES, fields);
        const present = lastGddr6Sample.current !== null;
        const readings = displaySensorSample(MEMORY_VALUES, lastGddr6Sample.current);
        setState((current) => ({
            ...current, ...fields, ...readings, gddr6_display_present: present, gddr6_waiting: present && !available,
        }));
    }, []);
    // Its own, slower cadence: unlike qam-sensors this walks /home looking for
    // the desktop's reviewed checkout and shells out to a second reader binary,
    // so it costs more than the other passive reads for a value that changes
    // far more slowly than clocks or usage.
    SP_REACT.useEffect(() => {
        if (!gddr6Live || gddr6Paused)
            return;
        void sampleGddr6();
        const timer = globalThis.setInterval(() => void sampleGddr6(), settings.refreshIntervalMs * 2);
        return () => globalThis.clearInterval(timer);
    }, [sampleGddr6, settings.refreshIntervalMs, gddr6Live, gddr6Paused]);
    // Turning GDDR6 on applies this boot's SMU patch when it is missing,
    // quietly and once per session; a refusal shows in the panel.
    const gddr6PatchTried = SP_REACT.useRef(false);
    SP_REACT.useEffect(() => { if (!gddr6Live)
        gddr6PatchTried.current = false; }, [gddr6Live]);
    SP_REACT.useEffect(() => {
        if (!gddr6Live || gddr6Paused || gddr6PatchTried.current)
            return;
        if (state.gddr6_reason !== "GDDR6_PATCH_INACTIVE" || state.gddr6_firmware_supported === false)
            return;
        gddr6PatchTried.current = true;
        void (async () => {
            try {
                const result = await applyGddr6Patch();
                if (result.ok === false)
                    setState((current) => ({ ...current, gddr6_patch_failure: result }));
                else {
                    const { ok: _ok, protocol: _protocol, error: _error, ...fields } = result;
                    setState((current) => ({ ...current, ...fields, gddr6_patch_failure: null }));
                }
            }
            catch (error) {
                setState((current) => ({ ...current, gddr6_patch_failure: failed(error) }));
            }
        })();
    }, [gddr6Live, gddr6Paused, state.gddr6_reason, state.gddr6_firmware_supported]);
    const execute = async (title, operation, kind = "none", cpuProgress) => {
        if (busyRef.current)
            return;
        busyRef.current = true;
        setBusy(true);
        if (kind === "cpu")
            setCpuError(null);
        if (cpuProgress)
            setCpuOperation({ ...cpuProgress, startedAt: Date.now() });
        try {
            const result = await operation();
            if (result.ok === false) {
                if (kind === "cpu")
                    setCpuError(result);
                setFeedback(result);
                toaster.toast({ title, body: failureLine(result) });
            }
            else {
                setState((current) => ({ ...current, ...result }));
                const rangeWrite = kind === "gpu" && Array.isArray(result.gpu_range);
                if (rangeWrite)
                    setHighSelection(result.gpu_range[0] === 1000 && result.gpu_range[1] > 2000 ? result.gpu_range[1] : 0);
                setFeedback(null);
                if (kind !== "none")
                    dirty.current[kind] = false;
                toaster.toast({ title, body: text.success });
                if (!rangeWrite)
                    await refresh("after");
            }
        }
        catch (error) {
            const result = failed(error);
            if (kind === "cpu")
                setCpuError(result);
            setFeedback(result);
            toaster.toast({ title, body: failureLine(result) });
        }
        finally {
            void sampleCpuTelemetry();
            busyRef.current = false;
            setBusy(false);
            setCpuOperation(null);
        }
    };
    const topology = validMasks(state.cu_masks);
    const liveMasks = SP_REACT.useMemo(() => topology ? state.cu_masks.slice() : [0, 0, 0, 0], [topology, state.cu_masks]);
    const driverMasks = SP_REACT.useMemo(() => validMasks(state.cu_driver_masks) ? state.cu_driver_masks.slice() : [0, 0, 0, 0], [state.cu_driver_masks]);
    const draftCUs = countWgps(cuDraft) * 2;
    const detectedFans = state.fan_channel_options?.filter((option) => option.available).map((option) => option.channel) ?? state.system_fan_channels ?? [];
    const fanDetected = detectedFans.includes(fanChannel);
    const liveFan = state.fan_channel_options?.find((option) => option.channel === fanChannel);
    const points = state.gpu_safe_point_ceilings ?? [];
    const liveHighPoint = points.find((point) => point.frequency === highSelection);
    const gpuReady = Boolean(state.gpu_governor_active ?? state.cyan_active);
    const governorName = state.gpu_governor === "oberon" ? "Oberon" : state.gpu_governor === "cyan" ? "Cyan" : "";
    const activeGpuProfiles = state.gpu_profiles ?? [];
    const cpuReady = Boolean(state.cpu_tuning_ready);
    const detectedCpu = state.cpu_detected_profile;
    // The cap the next run uses: the card's own, or the detection's for a manual scale.
    const cpuLimit = cpuManual ? (detectedCpu?.temperature ?? cpuTemperature) : cpuTemperature;
    const activeCpu = state.cpu_active_profile ?? detectedCpu?.active_profile;
    const manualReady = Boolean(detectedCpu?.ready && detectedCpu.same_boot && (state.cpu_manual_scale_ready ?? detectedCpu.manual_scale_ready));
    const manualFrequencyReady = Boolean(manualReady && detectedCpu?.frequency === cpuFrequency);
    // While the player is dragging the manual scale slider, this banner should
    // track what they are about to apply, not the last automatic detection —
    // otherwise "detected configuration" kept showing a stale scale the panel
    // was no longer staging.
    const detectedCpuSummary = cpuManual
        ? `${cpuFrequency} MHz · scale ${cpuScale}`
        : detectedCpu
            ? detectedCpu.requested_frequency === detectedCpu.frequency
                ? `${detectedCpu.frequency} MHz · scale ${detectedCpu.scale}`
                : `${text.cpuTarget} ${detectedCpu.requested_frequency} → ${detectedCpu.frequency} MHz · scale ${detectedCpu.scale}`
            : "";
    const manualScaleDescription = !manualReady
        ? text.runAutomaticFirst
        : manualFrequencyReady
            ? text.cpuManualHelp
            : `${text.cpuManualHelp} · ${detectedCpu?.frequency ?? "—"} MHz`;
    // Every bound the controls below use comes from the helper with the state.
    // The panel used to declare its own, and its CPU floor was 3500 against a
    // real 3100 — so 3100-3450 MHz was unreachable in Game Mode, and a profile
    // saved at 3200 on the Desktop was rounded up before being re-applied.
    const limits = state.contract;
    const cpuBounds = limits?.cpu;
    const cpuMin = cpuBounds?.frequency_range?.[0] ?? 3100;
    const cpuMax = cpuBounds?.frequency_range?.[1] ?? 4200;
    const cpuStep = cpuBounds?.frequency_step ?? 50;
    const vidMin = cpuBounds?.vid_range?.[0] ?? 950;
    const vidMax = cpuBounds?.vid_range?.[1] ?? 1325;
    const vidStep = cpuBounds?.vid_step ?? 5;
    const scaleMin = cpuBounds?.scale_range?.[0] ?? -50;
    const scaleMax = cpuBounds?.scale_range?.[1] ?? 0;
    const fanPump = liveFan?.role === "pump";
    const fanMin = Math.max(limits?.fan?.percent_range?.[0] ?? 20, fanPump ? PUMP_FLOOR_PERCENT : 0);
    const fanMax = limits?.fan?.percent_range?.[1] ?? 100;
    const fanStep = limits?.fan?.percent_step ?? 5;
    const selectedEstimatedVid = estimateCpuVid(cpuFrequency, cpuScale, cpuBounds?.vid_model);
    const activeMatchesTarget = cpuManual
        ? Boolean(activeCpu?.persistable && activeCpu.mode === "manual" && activeCpu.frequency === cpuFrequency && activeCpu.scale === cpuScale)
        : Boolean(activeCpu?.persistable && activeCpu.mode === "automatic" && detectedCpu?.requested_frequency === cpuFrequency && detectedCpu.requested_vid === cpuVid && detectedCpu.requested_temperature === cpuTemperature);
    const confirmCpu = (mode) => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: mode === "detect" ? (cpuManual ? text.cpuApplyManual : text.cpuApplyAuto) : text.install, strDescription: mode === "detect"
            ? cpuManual
                ? `${cpuFrequency} MHz · ${text.cpuScale} ${cpuScale} · VID ${text.estimated} ${selectedEstimatedVid} mV · ${cpuLimit}°C. ${text.manualApplyWarning}`
                : `${cpuFrequency} MHz · ${text.cpuVoltage} ${cpuVid} mV · ${cpuLimit}°C. ${text.automaticApplyWarning}`
            : `${activeCpu?.frequency ?? "—"} MHz · ${text.cpuScale} ${activeCpu?.scale ?? "—"} · ${activeCpu?.estimated_vid ?? "—"} mV ${text.estimated} · ${activeCpu?.temperature ?? cpuLimit}°C. ${text.installExactProfile}`, strOKButtonText: mode === "detect" ? (cpuManual ? text.cpuApplyManual : text.cpuApplyAuto) : text.install, onOK: () => {
            // The player stays where they are: this tab shows the run's progress itself.
            void execute("BC250 CPU", mode === "detect" ? (cpuManual ? () => applyCpuScale(cpuFrequency, cpuScale) : () => applyCpuTuning(cpuFrequency, cpuVid, cpuTemperature)) : installCpuService, "cpu", mode === "detect" ? { target: cpuFrequency, manual: cpuManual } : undefined);
        } }));
    return SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", style: { background: tokens.colors.panel, border: `1px solid ${tokens.colors.border}`, borderRadius: 12, boxSizing: "border-box", color: tokens.colors.text, minHeight: "100vh", padding: "12px 14px 72px", width: "100%" }, children: SP_JSX.jsxs(SettingsContext.Provider, { value: { settings, setSettings, gddr6: gddr6Session }, children: [SP_JSX.jsx("div", { ref: topRef }), stale ? SP_JSX.jsxs("div", { style: { alignItems: "center", background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.amber}`, borderRadius: 6, color: tokens.colors.amber, display: "flex", fontSize: 10, gap: 6, marginBottom: 10, padding: "6px 9px" }, children: [SP_JSX.jsx(FaClock, {}), text.stale, staleFailure ? SP_JSX.jsxs("span", { style: { fontFamily: "monospace" }, children: ["\u00B7 ", describeFailure(staleFailure).code] }) : null] }) : null, feedback ? SP_JSX.jsx(Notice, { failure: feedback, dismiss: () => setFeedback(null) }) : null, SP_JSX.jsx(DFL.Focusable, { "flow-children": "row", style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 8, display: "grid", gap: 4, gridTemplateColumns: "repeat(5,minmax(0,1fr))", marginBottom: 12, padding: 4 }, children: [
                        ["board", text.boardSetup, SP_JSX.jsx(LuSlidersHorizontal, { strokeWidth: NAV_STROKE })],
                        ["monitor", text.monitoring, SP_JSX.jsx(LuActivity, { strokeWidth: NAV_STROKE })],
                        ["sleep", text.sleepTab, SP_JSX.jsx(LuMoon, { strokeWidth: NAV_STROKE })],
                        ["memory", text.memoryAndVideo, SP_JSX.jsx(LuMemoryStick, { strokeWidth: NAV_STROKE })],
                        ["settings", text.settingsTab, SP_JSX.jsx(LuSettings, { strokeWidth: NAV_STROKE })],
                    ].map(([tab, label, tabIcon]) => {
                        const active = activeTab === tab;
                        return SP_JSX.jsx(PadButton, { label: label, onActivate: () => setActiveTab(tab), style: { alignItems: "center", background: active ? accent.focus_soft : "transparent", border: active ? `1px solid ${accent.focus}` : "1px solid transparent", color: active ? accent.focus : tokens.colors.subtle, display: "flex", fontSize: 18, height: 38, justifyContent: "center", padding: 0, width: "100%" }, children: tabIcon }, tab);
                    }) }), activeTab === "monitor" ? SP_JSX.jsx(MonitorTab, { state: state, cpuRun: cpuOperation ? { target: cpuOperation.target, elapsed: cpuElapsed } : null }) : null, activeTab === "memory" ? SP_JSX.jsx(MemoryTab, { state: state, busy: busy, execute: execute }) : null, activeTab === "sleep" ? SP_JSX.jsx(SleepTab, {}) : null, activeTab === "settings" ? SP_JSX.jsx(SettingsTab, { settings: settings, setSettings: setSettings, state: state, busy: busy, execute: execute }) : null, activeTab === "board" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(GameProfileCard, { state: state, busy: busy }), SP_JSX.jsx(SubNav, { value: boardSection, onChange: setBoardSection, items: [
                                { key: "gpu", label: "GPU", icon: SP_JSX.jsx(LuMicrochip, { strokeWidth: NAV_STROKE }), color: accent.focus, colorSoft: accent.focus_soft },
                                { key: "cpu", label: "CPU", icon: SP_JSX.jsx(LuCpu, { strokeWidth: NAV_STROKE }), color: accent.focus, colorSoft: accent.focus_soft },
                                { key: "cu", label: text.compute, icon: SP_JSX.jsx(LuGrid3X3, { strokeWidth: NAV_STROKE }), color: accent.focus, colorSoft: accent.focus_soft },
                                { key: "fan", label: text.fan, icon: SP_JSX.jsx(LuFan, { strokeWidth: NAV_STROKE }), color: accent.focus, colorSoft: accent.focus_soft },
                            ] }), busy && boardSection !== "cpu" ? SP_JSX.jsxs("div", { style: { alignItems: "center", background: accent.focus_soft, border: `1px solid ${accent.focus}`, borderRadius: 7, color: accent.focus, display: "flex", fontSize: 10, gap: 6, marginBottom: 10, padding: "7px 9px" }, children: [SP_JSX.jsx(FaClock, {}), text.operationInProgress] }) : null, boardSection === "gpu" ? SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "gpu", title: "GPU", trailing: governorName ? SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 9 }, children: governorName }) : undefined }), !loaded ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 10, marginBottom: 6 }, children: text.loadingGpu }) : SP_JSX.jsxs(SP_JSX.Fragment, { children: [gpuReady && state.gpu_dbus_responsive === false ? SP_JSX.jsxs("div", { style: { color: tokens.colors.amber, fontSize: 9, marginBottom: 6 }, children: [text.governorUnresponsive, " ", SP_JSX.jsx("span", { style: { fontFamily: "monospace" }, children: state.gpu_dbus_diagnosis?.code ?? "QUICK_ACCESS_GPU_DBUS" })] }) : null, !gpuReady ? SP_JSX.jsx("div", { style: { color: state.gpu_governor === "conflict" ? tokens.colors.red : tokens.colors.amber, fontSize: 9, marginBottom: 6 }, children: state.gpu_governor === "conflict" ? text.governorConflict : state.gpu_service_installed ? text.governorStopped : text.governorMissing }) : null, SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 6, gridTemplateColumns: `repeat(${activeGpuProfiles.length || 1},minmax(0,1fr))`, marginBottom: 6 }, children: activeGpuProfiles.map((profile) => {
                                                const current = state.gpu_range?.[0] === profile.min && state.gpu_range?.[1] === profile.max && (state.gpu_governor !== "cyan" || state.gpu_performance_enabled === false);
                                                const unavailable = profile.unavailable_reason ?? (!state.gpu_allowed_range || state.gpu_allowed_range[0] > profile.min || profile.max > state.gpu_allowed_range[1] ? "QUICK_ACCESS_GPU_ALLOWED" : undefined);
                                                return SP_JSX.jsx(ProfileCard, { title: gpuProfileName(profile), detail: `${ghz(profile.min)}–${ghz(profile.max)} GHz${unavailable ? ` · ${text.unavailable} (${unavailable})` : ""}`, current: current, disabled: busy || !gpuReady || Boolean(unavailable), preferredFocus: profile.key === (state.gpu_governor === "oberon" ? "oberon-1850" : "balanced"), onActivate: () => { void execute(`GPU · ${profile.name}`, () => applyGpuProfile(profile.key), "gpu"); } }, profile.key);
                                            }) }), points.length || state.gpu_governor === "cyan" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DisclosureRow, { label: text.more, value: points.length ? text.enabled : text.disabled, open: highOpen, disabled: busy || !gpuReady, onActivate: () => setHighOpen(!highOpen) }), highOpen ? SP_JSX.jsxs(Drawer, { children: [SP_JSX.jsx(HighPointsSwitch, { state: state, busy: busy, execute: execute }), points.length ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Divider, {}), SP_JSX.jsx(DrawerLabel, { children: text.advanced }), SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 5, gridTemplateColumns: "repeat(3,minmax(0,1fr))", marginBottom: 4 }, children: points.map((point, index) => {
                                                                        const current = point.frequency === liveHighPoint?.frequency;
                                                                        const allowed = Boolean(state.gpu_allowed_range && point.frequency <= state.gpu_allowed_range[1]);
                                                                        return SP_JSX.jsxs(PadButton, { label: `${ghz(point.frequency)} GHz`, disabled: busy || !gpuReady || !allowed, preferredFocus: current || (!liveHighPoint && index === 0), onActivate: () => { if (!current)
                                                                                void execute(`GPU · ${governorName || text.advanced}`, () => applyGpuSafePoint(point.frequency), "gpu"); }, style: { alignItems: "center", background: current ? accent.focus_soft : tokens.colors.panel, border: `1px solid ${current ? accent.focus : tokens.colors.border_soft}`, display: "flex", flexDirection: "column", gap: 1, height: 42, justifyContent: "center", padding: "3px 2px", width: "100%" }, children: [SP_JSX.jsxs("span", { style: { color: current ? accent.focus : tokens.colors.text, fontSize: 11, fontWeight: 700 }, children: [ghz(point.frequency), " GHz"] }), SP_JSX.jsxs("span", { style: { color: tokens.colors.subtle, fontSize: 8.5 }, children: [point.voltage, " mV"] })] }, point.frequency);
                                                                    }) })] }) : null] }) : null] }) : null, SP_JSX.jsx(VoltageLab, { state: state, busy: busy, execute: execute }), SP_JSX.jsx(CyanCompatibility, { state: state, busy: busy, execute: execute }), SP_JSX.jsx(GovernorServiceRow, { state: state, busy: busy, execute: execute })] })] }) : null, boardSection === "cu" ? SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "cu", title: text.compute, trailing: SP_JSX.jsxs("b", { style: { color: accent.focus, fontSize: 11 }, children: [draftCUs, "/40 ", text.target] }) }), state.cu_kernel_managed ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 10, marginBottom: 6 }, children: text.cuKernelManaged }) : null, state.cu_snapshot_warning ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 10, marginBottom: 6 }, children: text.snapshotWarning }) : null, cuConflict ? SP_JSX.jsxs("div", { style: { background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.amber}`, borderRadius: 6, color: tokens.colors.amber, fontSize: 10, marginBottom: 6, padding: 6 }, children: [text.external, SP_JSX.jsx("div", { style: { marginTop: 5 }, children: SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.restore, disabled: busy, onActivate: () => { dirty.current.cu = false; setCuConflict(false); setCuDraft(liveMasks); } }), SP_JSX.jsx(Action, { label: text.keep, disabled: busy, onActivate: () => setCuConflict(false) })] }) })] }) : null, topology ? SP_JSX.jsx(CuMatrix, { live: liveMasks, driver: driverMasks, draft: cuDraft, disabled: busy || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed)), change: (masks) => { dirty.current.cu = true; setCuConflict(false); setCuDraft(masks); }, minimum: () => toaster.toast({ title: text.compute, body: text.safeCuMinimum }) }) : SP_JSX.jsx("div", { style: { color: loaded ? tokens.colors.amber : tokens.colors.subtle, fontSize: 10, marginBottom: 6 }, children: loaded ? text.topologyUnavailable : text.loadingTopology }), SP_JSX.jsxs("div", { style: { minHeight: 78, width: "100%" }, children: [SP_JSX.jsxs(ActionRow, { marginBottom: 6, children: [SP_JSX.jsx(Action, { label: text.applyChanges, primary: true, disabled: busy || !topology || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed)) || sameMasks(cuDraft, liveMasks), onActivate: () => void execute("BC250 CU", () => applyCuTable(cuDraft), "cu") }), SP_JSX.jsx(Action, { label: text.save, disabled: busy || !topology || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed)), onActivate: () => void execute("BC250 CU", () => saveCuTable(cuDraft), "cu") })] }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.install, disabled: busy || Boolean(state.cu_kernel_managed) || Boolean(state.cu_service_installed) || !validMasks(state.cu_saved_masks ?? undefined), onActivate: () => void execute("BC250 CU", installCuService, "cu") }), SP_JSX.jsx(Action, { label: text.remove, danger: true, disabled: busy || !state.cu_service_installed, onActivate: () => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.remove, strDescription: text.liveRoutingUnchanged, strOKButtonText: text.remove, bDestructiveWarning: true, onOK: () => void execute("BC250 CU", removeCuService, "cu") })) })] })] })] }) : null, boardSection === "cpu" ? SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "cpu", title: "CPU" }), cpuError ? SP_JSX.jsx(InlineError, { failure: cpuError }) : null, cpuOperation ? SP_JSX.jsxs("div", { role: "status", "aria-live": "polite", style: { background: accent.focus_soft, border: `1px solid ${accent.focus}`, borderRadius: 7, marginBottom: 7, padding: "8px 9px" }, children: [SP_JSX.jsxs("div", { style: { alignItems: "center", display: "flex", gap: 7 }, children: [SP_JSX.jsx("span", { style: { background: accent.focus, borderRadius: "50%", boxShadow: `0 0 0 3px ${accent.focus_soft}`, height: 7, width: 7 } }), SP_JSX.jsx("b", { style: { color: accent.focus, flex: 1, fontSize: 11 }, children: text.cpuApplying }), SP_JSX.jsxs("span", { style: { color: tokens.colors.subtle, fontSize: 9 }, children: [text.elapsed, ": ", cpuElapsed, "s"] })] }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, margin: "4px 0 7px 14px" }, children: text.cpuPleaseWait }), SP_JSX.jsxs("div", { style: { display: "grid", gap: 5, gridTemplateColumns: "1fr 1fr" }, children: [SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, borderRadius: 5, padding: "5px 7px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.muted, display: "block", fontSize: 8 }, children: text.cpuLiveClock }), SP_JSX.jsxs("b", { style: { fontSize: 12 }, children: [state.cpu_frequency_mhz ?? "—", " MHz"] })] }), SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, borderRadius: 5, padding: "5px 7px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.muted, display: "block", fontSize: 8 }, children: text.cpuTarget }), SP_JSX.jsxs("b", { style: { fontSize: 12 }, children: [cpuOperation.target, " MHz"] })] })] })] }) : null, !loaded ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, margin: "0 2px 7px" }, children: text.loadingCpu })
                                    : !cpuReady ? SP_JSX.jsx("div", { style: { color: state.cpu_tuning_source === "detector-required" ? tokens.colors.subtle : tokens.colors.red, fontSize: 9, margin: "0 2px 7px" }, children: state.cpu_tuning_source === "stress-unavailable" ? text.stressMissing : (state.cpu_tuning_source === "detector-required" ? text.cpuNeedsDetection : (state.cpu_tuning_source === "helper-unavailable" ? text.cpuHelperUnavailable : text.cpuStatusUnavailable)) })
                                        : null, loaded && !cpuReady && state.cpu_tuning_error && state.cpu_tuning_source !== "detector-required" ? SP_JSX.jsx("div", { style: { color: tokens.colors.muted, fontSize: 8, margin: "-3px 2px 7px", overflowWrap: "anywhere" }, children: failureLine({ error: state.cpu_tuning_error, diagnosis: state.cpu_tuning_diagnosis }) }) : null, state.cpu_profiles?.length ? SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 6, gridTemplateColumns: `repeat(${state.cpu_profiles.length},minmax(0,1fr))`, marginBottom: 7 }, children: state.cpu_profiles.map((preset) => {
                                        const presetTemperature = preset.temperature ?? 90;
                                        const current = !cpuManual && cpuFrequency === preset.frequency && cpuVid === preset.vid && cpuTemperature === presetTemperature;
                                        return SP_JSX.jsx(ProfileCard, { title: cpuPresetName(preset), detail: `${ghz(preset.frequency)} GHz · ${presetTemperature}°C`, current: current, disabled: busy || !cpuReady, onActivate: () => { setCpuFrequency(preset.frequency); setCpuVid(preset.vid); setCpuTemperature(presetTemperature); setCpuManual(false); dirty.current.cpu = true; } }, preset.key);
                                    }) }) : null, detectedCpu?.ready ? SP_JSX.jsxs("div", { style: { alignItems: "center", background: tokens.colors.green_soft, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, display: "flex", fontSize: 9, gap: 6, justifyContent: "space-between", marginBottom: 6, padding: "6px 8px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: text.cpuDetected }), SP_JSX.jsx("b", { style: { color: tokens.colors.green }, children: detectedCpuSummary })] }) : null, SP_JSX.jsxs("div", { style: { borderTop: `1px solid ${tokens.colors.border_soft}`, paddingTop: 7 }, children: [SP_JSX.jsx(CompactSlider, { label: text.cpuFrequency, value: cpuFrequency, suffix: " MHz", min: cpuMin, max: cpuMax, step: cpuStep, disabled: busy || !cpuReady, onChange: (value) => { setCpuFrequency(Math.max(cpuMin, Math.min(cpuMax, Math.round(value / cpuStep) * cpuStep))); dirty.current.cpu = true; } }), SP_JSX.jsx(CompactSlider, { label: text.cpuVoltage, value: cpuVid, suffix: " mV", min: vidMin, max: vidMax, step: vidStep, disabled: busy || !cpuReady || cpuManual, onChange: (value) => { setCpuVid(Math.max(vidMin, Math.min(vidMax, Math.round(value / vidStep) * vidStep))); dirty.current.cpu = true; } }), !cpuManual && cpuVid >= vidMax - 25 ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 8, lineHeight: 1.3, margin: "-2px 2px 7px" }, children: text.cpuVidCeiling }) : null, SP_JSX.jsx("div", { title: manualScaleDescription, style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, fontSize: 11, marginBottom: 4, overflow: "hidden" }, children: SP_JSX.jsx(SwitchRow, { label: text.cpuManual, checked: cpuManual, disabled: busy || !manualReady, onChange: (checked) => { setCpuManual(checked); if (checked && detectedCpu) {
                                                    setCpuScale(activeCpu?.frequency === detectedCpu.frequency ? (activeCpu.scale ?? detectedCpu.scale) : detectedCpu.scale);
                                                } dirty.current.cpu = true; } }) }), cpuManual && detectedCpu && !manualFrequencyReady ? SP_JSX.jsxs("div", { style: { color: tokens.colors.amber, fontSize: 9, lineHeight: 1.3, margin: "-2px 2px 7px" }, children: [text.cpuManualHelp, " \u00B7 ", detectedCpu.frequency, " MHz"] }) : null, SP_JSX.jsx(CompactSlider, { label: text.cpuScale, value: cpuScale, suffix: "", min: scaleMin, max: scaleMax, step: 1, disabled: busy || !cpuManual || !manualFrequencyReady, onChange: (value) => { setCpuScale(Math.max(scaleMin, Math.min(scaleMax, Math.round(value)))); dirty.current.cpu = true; } }), cpuManual ? SP_JSX.jsxs("div", { style: { color: tokens.colors.disabled_text, display: "flex", fontSize: 9, justifyContent: "space-between", margin: "0 2px 7px" }, children: [SP_JSX.jsx("span", { children: `${text.cpuScale}: ${scaleMin}…${scaleMax}` }), SP_JSX.jsx("span", { children: `~${selectedEstimatedVid ?? "—"} mV` })] }) : null, SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: cpuManual ? text.cpuApplyManual : text.cpuApplyAuto, primary: true, disabled: busy || !cpuReady || (cpuManual && (!manualFrequencyReady || (selectedEstimatedVid ?? 0) > vidMax)), onActivate: () => confirmCpu("detect") }) })] }), SP_JSX.jsx("div", { style: { marginTop: 6, minHeight: 36 }, children: SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.install, disabled: busy || !activeMatchesTarget || Boolean(state.cpu_service_enabled), onActivate: () => confirmCpu("install") }), SP_JSX.jsx(Action, { label: text.remove, danger: true, disabled: busy || (!state.cpu_service_installed && !state.cpu_service_enabled), onActivate: () => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.remove, strDescription: text.serviceRemovedBootProfile, strOKButtonText: text.remove, bDestructiveWarning: true, onOK: () => void execute("BC250 CPU", removeCpuService, "cpu") })) })] }) })] }) : null, boardSection === "fan" ? SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "fan", title: text.fan }), SP_JSX.jsx(FanPresetRow, { state: state, busy: busy, execute: execute }), SP_JSX.jsxs(PadButton, { disabled: busy, onActivate: () => setFanOpen(!fanOpen), style: { alignItems: "center", display: "flex", fontSize: 11, height: 34, justifyContent: "space-between", marginBottom: 6, padding: "5px 9px", width: "100%" }, children: [SP_JSX.jsxs("span", { children: [fanTitle(fanChannel, liveFan), " \u00B7 ", fanDetected ? fanModeText(liveFan) : text.unavailable] }), SP_JSX.jsx("span", { style: { color: accent.focus }, children: fanOpen ? "▴" : "▾" })] }), fanOpen ? SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 5, gridTemplateColumns: "1fr 1fr", marginBottom: 7 }, children: fanChannels.map((channel) => { const option = state.fan_channel_options?.find((item) => item.channel === channel); const available = detectedFans.includes(channel); return SP_JSX.jsxs(PadButton, { disabled: busy || !available, preferredFocus: channel === fanChannel, onActivate: () => { selectionRef.current.fan = channel; setFanChannel(channel); setFanOpen(false); dirty.current.fan = false; const percent = option?.percent; if (percent != null)
                                            setFanDuty(percent); }, style: { background: channel === fanChannel ? accent.focus_soft : tokens.colors.panel_raised, border: `1px solid ${channel === fanChannel ? accent.focus : tokens.colors.border}`, color: channel === fanChannel ? accent.focus : tokens.colors.text, fontSize: 10, height: 34, padding: 4, width: "100%" }, children: ["PWM ", channel, " \u00B7 ", available ? `${option?.percent ?? "—"}%${option?.role === "pump" ? ` · ${text.fanPump}` : ""}` : text.unavailable] }, channel); }) }) : null, liveFan ? SP_JSX.jsx("div", { style: { color: liveFan.rpm_observed ? tokens.colors.subtle : tokens.colors.amber, fontSize: 9, lineHeight: 1.3, margin: "0 2px 6px" }, children: liveFan.rpm_observed ? `${text.fanRpmObserved}: ${liveFan.rpm} RPM` : `${text.fanUnverified}. ${fanChannel === 2 && !fanPump ? text.fanWiring : ""}` }) : null, fanPump ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 9, lineHeight: 1.3, margin: "0 2px 6px" }, children: text.fanPumpFloor }) : null, fanFault(liveFan) ? SP_JSX.jsx("div", { style: { color: tokens.colors.red, fontSize: 9, lineHeight: 1.3, margin: "0 2px 6px" }, children: fanFault(liveFan) }) : null, state.system_fan_policy && liveFan?.policy_mode && liveFan.policy_mode !== "firmware" ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.3, margin: "0 2px 6px" }, children: text.fanServiceDrives }) : null, SP_JSX.jsx(DFL.SliderField, { label: text.speed, value: fanDuty, min: fanMin, max: fanMax, step: fanStep, minimumDpadGranularity: fanStep, showValue: true, valueSuffix: "%", disabled: busy || !fanDetected, onChange: (value) => { dirty.current.fan = true; setFanDuty(Math.max(fanMin, Math.min(fanMax, Math.round(value / fanStep) * fanStep))); } }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "grid", style: { display: "grid", gap: 6, gridTemplateColumns: "1fr 1fr", marginTop: 6 }, children: [SP_JSX.jsx(Action, { label: text.apply, primary: true, disabled: busy || !fanDetected, onActivate: () => void execute(`PWM ${fanChannel}`, () => applyFanChannel(fanChannel, Math.max(fanMin, fanDuty)), "fan") }), SP_JSX.jsx(Action, { label: text.automatic, disabled: busy || !fanDetected, onActivate: () => void execute(`PWM ${fanChannel}`, () => applyFanChannel(fanChannel, "automatic"), "fan") })] }), state.system_fan_policy && state.system_fan_override ? SP_JSX.jsx(DFL.Focusable, { style: { marginTop: 6 }, children: SP_JSX.jsx(Action, { label: text.fanResume, disabled: busy, onActivate: () => void execute(text.fanResume, () => resumeFanService(), "fan") }) }) : null] }) : null] }) : null] }) });
}
// Decky's system-fan presets, named and tuned from the desktop's Fans page
// when the player exported them there. They never touch the pump channel.
function FanPresetRow({ state, busy, execute }) {
    const accent = ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const presets = state.fan_profiles?.length ? state.fan_profiles : [
        { key: "quiet", name: "", percent: 40 }, { key: "balanced", name: "", percent: 60 }, { key: "boost", name: "", percent: 80 },
    ];
    const available = (state.system_fan_channels ?? []).length > 0;
    const options = [...presets.map((preset) => ({ key: preset.key, label: presetLabel(preset.key, presets), detail: `${preset.percent}%` })), { key: "automatic", label: text.automatic, detail: "BIOS" }];
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, margin: "0 2px 4px" }, children: text.fanPresets }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.35, margin: "0 2px 4px" }, children: text.fanPresetsHint }), SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 5, gridTemplateColumns: "repeat(4,minmax(0,1fr))", marginBottom: 8 }, children: options.map((option) => {
                    const current = state.system_fan_preset === option.key;
                    return SP_JSX.jsxs(PadButton, { disabled: busy || !available, preferredFocus: current, onActivate: () => { if (!current)
                            void execute(`${text.fans} · ${option.label}`, () => applySystemFanPreset(option.key), "fan"); }, style: { alignItems: "center", background: current ? accent.focus_soft : tokens.colors.panel_raised, border: `1px solid ${current ? accent.focus : tokens.colors.border}`, display: "flex", flexDirection: "column", gap: 1, height: 44, justifyContent: "center", minWidth: 0, padding: "4px 3px", width: "100%" }, children: [SP_JSX.jsx("span", { style: { color: current ? accent.focus : tokens.colors.text, fontSize: 10, fontWeight: 650, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", width: "100%" }, children: option.label }), SP_JSX.jsx("span", { style: { color: current ? accent.focus : tokens.colors.subtle, fontSize: 9 }, children: option.detail })] }, option.key);
                }) })] });
}
// The running game's own GPU profile and fan preset. Saved choices are names
// the panel already offers; Decky applies them when the game starts and puts
// the previous ones back when it ends, whether or not this panel is open.
function GameProfileCard({ state, busy }) {
    const accent = ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
    const game = useRunningGame();
    const [store, setStore] = SP_REACT.useState({});
    const [editing, setEditing] = SP_REACT.useState(false);
    const [listOpen, setListOpen] = SP_REACT.useState(false);
    const [working, setWorking] = SP_REACT.useState(false);
    const workingRef = SP_REACT.useRef(false);
    const [draftGpu, setDraftGpu] = SP_REACT.useState(null);
    const [draftFan, setDraftFan] = SP_REACT.useState(null);
    const load = SP_REACT.useCallback(async () => {
        try {
            const result = await getGameProfiles();
            if (result.ok !== false)
                setStore(result);
        }
        catch { /* retried on the next change */ }
    }, []);
    SP_REACT.useEffect(() => { void load(); gameStoreListeners.add(load); return () => { gameStoreListeners.delete(load); }; }, [load]);
    SP_REACT.useEffect(() => { void load(); setEditing(false); }, [game?.appId, load]);
    const games = store.games ?? [];
    const saved = game ? games.find((entry) => entry.app_id === game.appId) : undefined;
    const active = Boolean(game && store.session?.app_id === game.appId);
    const enabled = store.enabled !== false;
    const gpuProfiles = state.gpu_profiles ?? [];
    const fanPresets = state.fan_profiles ?? [];
    const run = async (operation) => {
        if (workingRef.current)
            return;
        workingRef.current = true;
        setWorking(true);
        try {
            const result = await operation();
            if (result.ok === false)
                toaster.toast({ title: text.perGameProfiles, body: failureLine(result) });
        }
        catch (error) {
            toaster.toast({ title: text.perGameProfiles, body: failureLine(failed(error)) });
        }
        finally {
            workingRef.current = false;
            setWorking(false);
            await load();
        }
    };
    const beginEdit = () => { setDraftGpu(saved?.gpu ?? null); setDraftFan(saved?.fan ?? null); setEditing(true); };
    const save = () => {
        if (!game)
            return;
        void run(async () => {
            const result = await saveGameProfile(game.appId, game.name, draftGpu, draftFan);
            if (result.ok === false)
                return result;
            setEditing(false);
            // Playing it right now: the new choice takes effect at once.
            if (result.enabled !== false)
                await onGameStart(game.appId, game.name, true);
            return result;
        });
    };
    const remove = (appId) => void run(async () => {
        const result = await removeGameProfile(appId);
        if (store.session?.app_id === appId)
            await onGameStop(appId);
        if (runningGame?.appId === appId)
            setRunningGame(runningGame);
        return result;
    });
    const toggle = (next) => void run(async () => {
        const result = await setGameProfilesEnabled(next);
        if (!next && store.session)
            await gameStopped(store.session.app_id).then(notifyGameStore);
        if (next && game)
            await onGameStart(game.appId, game.name);
        return result;
    });
    const pill = (icon, label) => SP_JSX.jsxs("span", { style: { alignItems: "center", background: tokens.colors.panel_raised, borderRadius: 10, color: tokens.colors.muted, display: "inline-flex", fontSize: 9, gap: 4, maxWidth: "100%", padding: "2px 8px 2px 6px" }, children: [icon, SP_JSX.jsx("span", { style: { overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: label })] });
    const profilePills = (entry) => SP_JSX.jsxs("span", { style: { display: "flex", flexWrap: "wrap", gap: 4 }, children: [pill(SP_JSX.jsx(LuMicrochip, { strokeWidth: 1.75 }), gpuLabel(entry.gpu, gpuProfiles)), pill(SP_JSX.jsx(LuFan, { strokeWidth: 1.75 }), presetLabel(entry.fan, fanPresets))] });
    const gpuOptions = [{ key: "none", label: text.unchanged }, ...gpuProfiles.map((profile) => ({ key: profile.key, label: gpuProfileName(profile) }))];
    const fanOptions = [{ key: "none", label: text.unchanged }, ...["quiet", "balanced", "boost", "automatic"].map((key) => ({ key, label: presetLabel(key, fanPresets) }))];
    return SP_JSX.jsxs("section", { style: { background: tokens.colors.panel_alt, border: `1px solid ${active ? accent.focus : tokens.colors.border}`, borderRadius: 10, marginBottom: 10, padding: "8px 8px 4px" }, children: [SP_JSX.jsx(SectionTitle, { kind: "game", title: text.perGameProfiles, trailing: active ? SP_JSX.jsx("span", { style: { background: accent.focus_soft, borderRadius: 8, color: accent.focus, fontSize: 8, fontWeight: 800, letterSpacing: .4, padding: "1px 6px" }, children: text.gameProfileActive }) : undefined }), SP_JSX.jsx(SwitchRow, { label: text.applyAutomatically, checked: enabled, disabled: working, onChange: toggle }), !game ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9.5, lineHeight: 1.4, margin: "0 8px 8px" }, children: text.gameNotRunning }) : SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsxs("div", { style: { background: tokens.colors.panel, borderRadius: 8, display: "flex", flexDirection: "column", gap: 5, margin: "2px 0 8px", padding: "8px 9px" }, children: [SP_JSX.jsxs("div", { style: { alignItems: "center", display: "flex", gap: 6 }, children: [SP_JSX.jsx(LuGamepad2, { strokeWidth: 1.5, color: active ? accent.focus : tokens.colors.subtle }), SP_JSX.jsx("span", { style: { color: tokens.colors.text, flex: 1, fontSize: 12, fontWeight: 700, minWidth: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: game.name })] }), saved ? profilePills(saved) : SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 9 }, children: text.gameNoProfile })] }), !editing ? SP_JSX.jsxs(ActionRow, { marginBottom: 8, children: [SP_JSX.jsx(Action, { label: saved ? text.editProfile : text.assignProfile, primary: !saved, disabled: working || busy, onActivate: beginEdit }), saved ? SP_JSX.jsx(Action, { label: text.removeGame, danger: true, disabled: working, onActivate: () => remove(saved.app_id) }) : null] }) : SP_JSX.jsxs(Drawer, { children: [SP_JSX.jsx(DrawerLabel, { children: "GPU" }), SP_JSX.jsx(Segmented, { disabled: working, value: draftGpu ?? "none", columns: Math.min(4, gpuOptions.length), onChange: (key) => setDraftGpu(key === "none" ? null : key), options: gpuOptions }), SP_JSX.jsx(DrawerLabel, { children: text.fans }), SP_JSX.jsx(Segmented, { disabled: working, value: draftFan ?? "none", columns: 3, onChange: (key) => setDraftFan(key === "none" ? null : key), options: fanOptions }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.35, margin: "0 2px 8px" }, children: text.gameCpuNote }), SP_JSX.jsxs(ActionRow, { marginBottom: 2, children: [SP_JSX.jsx(Action, { label: text.gameProfileSave, primary: true, disabled: working || (!draftGpu && !draftFan), onActivate: save }), SP_JSX.jsx(Action, { label: text.cancel, disabled: working, onActivate: () => setEditing(false) })] })] })] }), SP_JSX.jsx(DisclosureRow, { label: text.savedGames, value: String(games.length), open: listOpen, onActivate: () => setListOpen(!listOpen) }), listOpen ? SP_JSX.jsx("div", { style: { background: tokens.colors.panel, borderRadius: 8, marginBottom: 6, padding: "2px 8px" }, children: SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", children: !games.length ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, padding: "7px 0" }, children: text.gamesEmpty }) : games.map((entry, index) => SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", style: { alignItems: "center", borderTop: index ? `1px solid ${tokens.colors.border_soft}` : "none", display: "grid", gap: 8, gridTemplateColumns: "1fr 30px", padding: "6px 0" }, children: [SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 4, minWidth: 0 }, children: [SP_JSX.jsx("span", { style: { fontSize: 10.5, fontWeight: 650, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: entry.name || appName(Number(entry.app_id)) }), profilePills(entry)] }), SP_JSX.jsx(PadButton, { label: text.removeGame, disabled: working, onActivate: () => remove(entry.app_id), style: { alignItems: "center", background: tokens.colors.red_soft, border: `1px solid ${tokens.colors.red_soft}`, color: tokens.colors.red, display: "flex", fontSize: 14, height: 30, justifyContent: "center", padding: 0, width: "100%" }, children: SP_JSX.jsx(LuTrash2, { strokeWidth: 1.75 }) })] }, entry.app_id)) }) }) : null] });
}
function SleepTab() {
    useAccent();
    const [sleep, setSleep] = SP_REACT.useState(null);
    const [working, setWorking] = SP_REACT.useState(false);
    const [openDrawer, setOpenDrawer] = SP_REACT.useState(null);
    const load = SP_REACT.useCallback(async () => {
        try {
            setSleep(await getSleepStatus());
        }
        catch (error) {
            setSleep({ available: false, installed: false, error: String(error), problems: [] });
        }
    }, []);
    SP_REACT.useEffect(() => { void load(); }, [load]);
    const act = async (title, op) => {
        if (working)
            return;
        setWorking(true);
        try {
            const res = await op();
            toaster.toast({ title, body: res.ok === false ? failureLine(res) : text.success });
        }
        catch (error) {
            toaster.toast({ title, body: failureLine(failed(error)) });
        }
        finally {
            setWorking(false);
            await load();
        }
    };
    if (!sleep) {
        return SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "sleep", title: text.sleepTitle }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 10, padding: "6px 2px" }, children: text.sleepLoading })] });
    }
    if (!sleep.available || !sleep.installed) {
        return SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "sleep", title: text.sleepTitle }), SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 8, padding: "10px 10px" }, children: [SP_JSX.jsx("div", { style: { color: tokens.colors.text, fontSize: 11, fontWeight: 650, marginBottom: 4 }, children: text.sleepNotInstalled }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9.5, lineHeight: 1.4 }, children: text.sleepInstallHint })] })] });
    }
    const mode = sleep.mode ?? "s3";
    const shutdownMode = sleep.shutdown_mode ?? "default";
    const diskMode = sleep.hibernate_disk_mode ?? "platform";
    const modeDesc = mode === "hibernate" ? text.sleepDescS4 : mode === "pause" ? text.sleepDescPause : text.sleepDescS3;
    const problems = sleep.problems ?? [];
    const powerSummary = `${shutdownMode === "wake" ? text.sleepShutdownWake : text.sleepShutdownDefault} · ${diskMode === "shutdown" ? text.sleepDiskShutdown : text.sleepDiskPlatform}`;
    const statusSummary = problems.length ? `${problems.length}` : sleep.s3_ready ? text.sleepReady : text.sleepOff;
    const headerPillBg = sleep.pause_active ? tokens.colors.amber_soft : sleep.s3_ready ? tokens.colors.green_soft : tokens.colors.red_soft;
    const headerPillFg = sleep.pause_active ? tokens.colors.amber : sleep.s3_ready ? tokens.colors.green : tokens.colors.red;
    const headerPillText = sleep.pause_active ? text.sleepModePause : sleep.bios ? `BIOS ${sleep.bios}` : statusSummary;
    return SP_JSX.jsxs("section", { style: { marginBottom: 8 }, children: [SP_JSX.jsx(SectionTitle, { kind: "sleep", title: text.sleepTitle, trailing: SP_JSX.jsx("span", { style: { background: headerPillBg, borderRadius: 10, color: headerPillFg, fontSize: 9, fontWeight: 650, padding: "2px 8px", whiteSpace: "nowrap" }, children: headerPillText }) }), SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 10, marginBottom: 8, padding: "8px 8px 7px" }, children: [SP_JSX.jsx(DrawerLabel, { children: text.sleepMode }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 6, gridTemplateColumns: "repeat(3,minmax(0,1fr))", marginBottom: 6 }, children: [SP_JSX.jsx(ProfileCard, { title: text.sleepModeS3, detail: "~10 W \u00B7 ACPI", current: mode === "s3", disabled: working, preferredFocus: mode === "s3", onActivate: () => { if (mode !== "s3")
                                    void act(text.sleepTab, () => setSleepMode("s3")); } }), SP_JSX.jsx(ProfileCard, { title: text.sleepModeS4, detail: text.sleepDiskStorage, current: mode === "hibernate", disabled: working, preferredFocus: mode === "hibernate", onActivate: () => { if (mode !== "hibernate")
                                    void act(text.sleepTab, () => setSleepMode("hibernate")); } }), SP_JSX.jsx(ProfileCard, { title: text.sleepModePause, detail: sleep.unlocked_8_cores ? text.sleepEightCores : text.sleepInstant, current: mode === "pause", disabled: working, preferredFocus: mode === "pause", onActivate: () => { if (mode !== "pause")
                                    void act(text.sleepTab, () => setSleepMode("pause")); } })] }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.35, padding: "0 2px" }, children: modeDesc }), mode === "s3" && sleep.unlocked_8_cores ? (SP_JSX.jsx("div", { style: { borderLeft: `2px solid ${tokens.colors.amber}`, color: tokens.colors.amber, fontSize: 8.8, lineHeight: 1.35, marginTop: 6, paddingLeft: 7 }, children: text.sleepUnlockedWarn })) : null] }), SP_JSX.jsxs("div", { style: { background: tokens.colors.panel_alt, border: `1px solid ${tokens.colors.border}`, borderRadius: 10, marginBottom: 8, padding: "8px 8px 6px" }, children: [SP_JSX.jsx(DrawerLabel, { children: text.sleepActions }), SP_JSX.jsx(ActionRow, { marginBottom: 6, children: sleep.pause_active ? (SP_JSX.jsx(Action, { label: text.sleepResumeNow, primary: true, disabled: working, onActivate: () => void act(text.sleepResumeNow, triggerWake) })) : (SP_JSX.jsx(Action, { label: text.sleepNow, primary: true, disabled: working, onActivate: () => void act(text.sleepNow, triggerSleep) })) }), SP_JSX.jsxs(ActionRow, { marginBottom: 2, children: [SP_JSX.jsx(Action, { label: sleep.pause_active ? text.sleepNow : text.sleepPauseNow, disabled: working, onActivate: () => void act(sleep.pause_active ? text.sleepNow : text.sleepPauseNow, sleep.pause_active ? triggerSleep : triggerPause) }), SP_JSX.jsx(Action, { label: text.sleepHibernateNow, disabled: working || !sleep.hibernate_ready, onActivate: () => void act(text.sleepHibernateNow, triggerHibernate) })] })] }), SP_JSX.jsx(DisclosureRow, { label: text.sleepPowerOff, value: powerSummary, open: openDrawer === "power", onActivate: () => setOpenDrawer(openDrawer === "power" ? null : "power") }), openDrawer === "power" ? (SP_JSX.jsxs(Drawer, { children: [SP_JSX.jsx(DrawerLabel, { children: text.sleepPowerOff }), SP_JSX.jsx(Segmented, { disabled: working, value: shutdownMode, columns: 2, onChange: (next) => { if (next !== shutdownMode)
                            void act(text.sleepPowerOff, () => setSleepShutdownMode(next)); }, options: [
                            { key: "default", label: text.sleepShutdownDefault },
                            { key: "wake", label: text.sleepShutdownWake },
                        ] }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.35, margin: "-2px 2px 4px" }, children: shutdownMode === "wake" ? text.sleepShutdownWakeDesc : text.sleepShutdownDefaultDesc }), SP_JSX.jsx(Divider, {}), SP_JSX.jsx(DrawerLabel, { children: text.sleepHibernateDisk }), SP_JSX.jsx(Segmented, { disabled: working, value: diskMode, columns: 2, onChange: (next) => { if (next !== diskMode)
                            void act(text.sleepHibernateDisk, () => setSleepHibernateMode(next)); }, options: [
                            { key: "platform", label: text.sleepDiskPlatform },
                            { key: "shutdown", label: text.sleepDiskShutdown },
                        ] }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.35, margin: "-2px 2px 2px" }, children: text.sleepDiskDesc })] })) : null, SP_JSX.jsx(DisclosureRow, { label: text.sleepStatus, value: statusSummary, warn: problems.length > 0 || !sleep.s3_ready, open: openDrawer === "status", onActivate: () => setOpenDrawer(openDrawer === "status" ? null : "status") }), openDrawer === "status" ? (SP_JSX.jsxs(Drawer, { children: [SP_JSX.jsx(StatusRow, { label: "ACPI S3", value: sleep.s3_ready ? text.sleepReady : text.sleepOff, active: Boolean(sleep.s3_ready) }), SP_JSX.jsx(StatusRow, { label: text.sleepHibernateStatus, value: sleep.hibernate_ready ? text.sleepReady : text.sleepOff, active: Boolean(sleep.hibernate_ready) }), SP_JSX.jsx(StatusRow, { label: text.sleepModule, value: sleep.bc250_pm_loaded ? text.sleepReady : text.sleepOff, active: Boolean(sleep.bc250_pm_loaded) }), SP_JSX.jsx(StatusRow, { label: text.sleepThreads, value: `${sleep.cpu_threads_online || "—"} / ${sleep.cpu_threads_present ?? "—"}`, active: null }), problems.length ? (SP_JSX.jsx("div", { style: { background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.amber}`, borderRadius: 6, color: tokens.colors.amber, fontSize: 9, lineHeight: 1.4, marginTop: 6, padding: "6px 8px" }, children: problems.map((p, idx) => SP_JSX.jsxs("div", { children: ["\u2022 ", p] }, idx)) })) : null] })) : null] });
}
function SettingsTab({ settings, setSettings, state, busy, execute }) {
    const accent = ACCENT_SWATCHES[settings.accent];
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "settings", title: text.accentColor }), SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 6, gridTemplateColumns: "repeat(3,minmax(0,1fr))" }, children: ACCENT_KEYS.map((key) => {
                            const swatch = ACCENT_SWATCHES[key];
                            const active = settings.accent === key;
                            return SP_JSX.jsxs(PadButton, { preferredFocus: active, onActivate: () => setSettings({ ...settings, accent: key }), style: { alignItems: "center", background: active ? swatch.focus_soft : tokens.colors.panel_raised, border: `1px solid ${active ? swatch.focus : tokens.colors.border}`, display: "flex", flexDirection: "column", gap: 4, height: 48, justifyContent: "center", width: "100%" }, children: [SP_JSX.jsx("span", { style: { background: swatch.focus, border: `1px solid ${tokens.colors.border_strong}`, borderRadius: "50%", height: 14, width: 14 } }), SP_JSX.jsx("span", { style: { color: active ? swatch.focus : tokens.colors.subtle, fontSize: 9, fontWeight: 650 }, children: swatch.label })] }, key);
                        }) })] }), SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "settings", title: text.refreshInterval }), SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 6, gridTemplateColumns: "repeat(4,minmax(0,1fr))" }, children: REFRESH_INTERVAL_OPTIONS.map((ms) => {
                            const active = settings.refreshIntervalMs === ms;
                            return SP_JSX.jsxs(PadButton, { preferredFocus: active, onActivate: () => setSettings({ ...settings, refreshIntervalMs: ms }), style: { alignItems: "center", background: active ? accent.focus_soft : tokens.colors.panel_raised, border: `1px solid ${active ? accent.focus : tokens.colors.border}`, color: active ? accent.focus : tokens.colors.text, display: "flex", fontSize: 11, fontWeight: 650, height: 36, justifyContent: "center", width: "100%" }, children: [ms / 1000, "s"] }, ms);
                        }) }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 9, lineHeight: 1.4, margin: "6px 2px 0" }, children: text.refreshIntervalHint })] }), SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { kind: "settings", title: text.sensorLayout }), SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { display: "grid", gap: 6, gridTemplateColumns: "1fr 1fr" }, children: [["grid", text.layoutGrid], ["list", text.layoutList]].map(([layout, label]) => {
                            const active = settings.sensorLayout === layout;
                            return SP_JSX.jsx(PadButton, { preferredFocus: active, onActivate: () => setSettings({ ...settings, sensorLayout: layout }), style: { alignItems: "center", background: active ? accent.focus_soft : tokens.colors.panel_raised, border: `1px solid ${active ? accent.focus : tokens.colors.border}`, color: active ? accent.focus : tokens.colors.text, display: "flex", fontSize: 11, fontWeight: 650, height: 36, justifyContent: "center", width: "100%" }, children: label }, layout);
                        }) })] })] });
}
var index = definePlugin(() => {
    // Registered with the plugin, not the panel: per-game profiles follow
    // games while the Quick Access menu is closed, which is nearly always.
    const lifetime = globalThis.SteamClient?.GameSessions?.RegisterForAppLifetimeNotifications?.(onAppLifetime);
    // A game already running when Decky (re)loaded the plugin.
    const current = DFL.Router.MainRunningApp;
    if (current?.appid) {
        runningInstances.set(String(current.appid), new Set([0]));
        void onGameStart(String(current.appid), current.display_name || appName(Number(current.appid)));
    }
    return {
        name: "BC250 Quick Access",
        titleView: SP_JSX.jsx("div", { className: DFL.staticClasses.Title, children: "BC250 Quick Access" }),
        content: SP_JSX.jsx(Content, {}),
        icon: SP_JSX.jsx(FaMicrochip, {}),
        onDismount() { lifetime?.unregister?.(); },
    };
});

export { index as default };
//# sourceMappingURL=index.js.map
