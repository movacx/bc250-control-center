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
function FaMicrochip (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M416 48v416c0 26.51-21.49 48-48 48H144c-26.51 0-48-21.49-48-48V48c0-26.51 21.49-48 48-48h224c26.51 0 48 21.49 48 48zm96 58v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42V88h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zm0 96v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42v-48h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zm0 96v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42v-48h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zm0 96v12a6 6 0 0 1-6 6h-18v6a6 6 0 0 1-6 6h-42v-48h42a6 6 0 0 1 6 6v6h18a6 6 0 0 1 6 6zM30 376h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6zm0-96h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6zm0-96h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6zm0-96h42v48H30a6 6 0 0 1-6-6v-6H6a6 6 0 0 1-6-6v-12a6 6 0 0 1 6-6h18v-6a6 6 0 0 1 6-6z"},"child":[]}]})(props);
}

// THIS FILE IS AUTO GENERATED
function LuTriangleAlert (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"},"child":[]},{"tag":"path","attr":{"d":"M12 9v4"},"child":[]},{"tag":"path","attr":{"d":"M12 17h.01"},"child":[]}]})(props);
}function LuSlidersHorizontal (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"line","attr":{"x1":"21","x2":"14","y1":"4","y2":"4"},"child":[]},{"tag":"line","attr":{"x1":"10","x2":"3","y1":"4","y2":"4"},"child":[]},{"tag":"line","attr":{"x1":"21","x2":"12","y1":"12","y2":"12"},"child":[]},{"tag":"line","attr":{"x1":"8","x2":"3","y1":"12","y2":"12"},"child":[]},{"tag":"line","attr":{"x1":"21","x2":"16","y1":"20","y2":"20"},"child":[]},{"tag":"line","attr":{"x1":"12","x2":"3","y1":"20","y2":"20"},"child":[]},{"tag":"line","attr":{"x1":"14","x2":"14","y1":"2","y2":"6"},"child":[]},{"tag":"line","attr":{"x1":"8","x2":"8","y1":"10","y2":"14"},"child":[]},{"tag":"line","attr":{"x1":"16","x2":"16","y1":"18","y2":"22"},"child":[]}]})(props);
}function LuSettings (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"},"child":[]},{"tag":"circle","attr":{"cx":"12","cy":"12","r":"3"},"child":[]}]})(props);
}function LuMoon (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"},"child":[]}]})(props);
}function LuMonitor (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"rect","attr":{"width":"20","height":"14","x":"2","y":"3","rx":"2"},"child":[]},{"tag":"line","attr":{"x1":"8","x2":"16","y1":"21","y2":"21"},"child":[]},{"tag":"line","attr":{"x1":"12","x2":"12","y1":"17","y2":"21"},"child":[]}]})(props);
}function LuMicrochip (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M18 12h2"},"child":[]},{"tag":"path","attr":{"d":"M18 16h2"},"child":[]},{"tag":"path","attr":{"d":"M18 20h2"},"child":[]},{"tag":"path","attr":{"d":"M18 4h2"},"child":[]},{"tag":"path","attr":{"d":"M18 8h2"},"child":[]},{"tag":"path","attr":{"d":"M4 12h2"},"child":[]},{"tag":"path","attr":{"d":"M4 16h2"},"child":[]},{"tag":"path","attr":{"d":"M4 20h2"},"child":[]},{"tag":"path","attr":{"d":"M4 4h2"},"child":[]},{"tag":"path","attr":{"d":"M4 8h2"},"child":[]},{"tag":"path","attr":{"d":"M8 2a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2h-1.5c-.276 0-.494.227-.562.495a2 2 0 0 1-3.876 0C9.994 2.227 9.776 2 9.5 2z"},"child":[]}]})(props);
}function LuMemoryStick (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M6 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M10 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M14 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M18 19v-3"},"child":[]},{"tag":"path","attr":{"d":"M8 11V9"},"child":[]},{"tag":"path","attr":{"d":"M16 11V9"},"child":[]},{"tag":"path","attr":{"d":"M12 11V9"},"child":[]},{"tag":"path","attr":{"d":"M2 15h20"},"child":[]},{"tag":"path","attr":{"d":"M2 7a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v1.1a2 2 0 0 0 0 3.837V17a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-5.1a2 2 0 0 0 0-3.837Z"},"child":[]}]})(props);
}function LuListStart (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M16 12H3"},"child":[]},{"tag":"path","attr":{"d":"M16 18H3"},"child":[]},{"tag":"path","attr":{"d":"M10 6H3"},"child":[]},{"tag":"path","attr":{"d":"M21 18V8a2 2 0 0 0-2-2h-5"},"child":[]},{"tag":"path","attr":{"d":"m16 8-2-2 2-2"},"child":[]}]})(props);
}function LuLibrary (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"m16 6 4 14"},"child":[]},{"tag":"path","attr":{"d":"M12 6v14"},"child":[]},{"tag":"path","attr":{"d":"M8 8v12"},"child":[]},{"tag":"path","attr":{"d":"M4 4v16"},"child":[]}]})(props);
}function LuGrid3X3 (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"rect","attr":{"width":"18","height":"18","x":"3","y":"3","rx":"2"},"child":[]},{"tag":"path","attr":{"d":"M3 9h18"},"child":[]},{"tag":"path","attr":{"d":"M3 15h18"},"child":[]},{"tag":"path","attr":{"d":"M9 3v18"},"child":[]},{"tag":"path","attr":{"d":"M15 3v18"},"child":[]}]})(props);
}function LuGamepad2 (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"line","attr":{"x1":"6","x2":"10","y1":"11","y2":"11"},"child":[]},{"tag":"line","attr":{"x1":"8","x2":"8","y1":"9","y2":"13"},"child":[]},{"tag":"line","attr":{"x1":"15","x2":"15.01","y1":"12","y2":"12"},"child":[]},{"tag":"line","attr":{"x1":"18","x2":"18.01","y1":"10","y2":"10"},"child":[]},{"tag":"path","attr":{"d":"M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5z"},"child":[]}]})(props);
}function LuFan (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M10.827 16.379a6.082 6.082 0 0 1-8.618-7.002l5.412 1.45a6.082 6.082 0 0 1 7.002-8.618l-1.45 5.412a6.082 6.082 0 0 1 8.618 7.002l-5.412-1.45a6.082 6.082 0 0 1-7.002 8.618l1.45-5.412Z"},"child":[]},{"tag":"path","attr":{"d":"M12 12v.01"},"child":[]}]})(props);
}function LuCpu (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"rect","attr":{"width":"16","height":"16","x":"4","y":"4","rx":"2"},"child":[]},{"tag":"rect","attr":{"width":"6","height":"6","x":"9","y":"9","rx":"1"},"child":[]},{"tag":"path","attr":{"d":"M15 2v2"},"child":[]},{"tag":"path","attr":{"d":"M15 20v2"},"child":[]},{"tag":"path","attr":{"d":"M2 15h2"},"child":[]},{"tag":"path","attr":{"d":"M2 9h2"},"child":[]},{"tag":"path","attr":{"d":"M20 15h2"},"child":[]},{"tag":"path","attr":{"d":"M20 9h2"},"child":[]},{"tag":"path","attr":{"d":"M9 2v2"},"child":[]},{"tag":"path","attr":{"d":"M9 20v2"},"child":[]}]})(props);
}function LuArrowLeft (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"m12 19-7-7 7-7"},"child":[]},{"tag":"path","attr":{"d":"M19 12H5"},"child":[]}]})(props);
}function LuActivity (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"},"child":[]}]})(props);
}

const styles = `
.bc250-panel, .bc250-dialog {
  --bc250-accent: #84b6ff;
  --bc250-wash: rgba(132, 182, 255, .12);
  --bc250-divider: rgba(235, 244, 255, .16);
  --bc250-secondary: #b8c4d3;
  --bc250-foreground: #dce5ef;
  --bc250-focus: #94b4ca;
  --bc250-focus-fill: #263947;
  min-width: 0;
}
.bc250-panel {
  box-sizing: border-box;
  container-type: inline-size;
  padding: 4px 12px 16px;
  width: 100%;
}
.bc250-panel .bc250-menu { display: grid; gap: 4px; }
.bc250-panel .bc250-menu .bc250-list-button {
  padding-inline: 10px;
}
.bc250-panel .bc250-label { display: flex; align-items: center; gap: 10px; min-width: 0; }
.bc250-panel .bc250-label > span { min-width: 0; }
.bc250-icon { display: inline-flex; flex: none; color: inherit; opacity: .85; }
.bc250-icon svg { width: 17px; height: 17px; }
.bc250-panel .bc250-segments .bc250-label { justify-content: center; gap: 5px; }
.bc250-panel .bc250-segments .bc250-icon svg { width: 14px; height: 14px; }
@container (max-width: 340px) {
  .bc250-panel .bc250-segments .bc250-icon { display: none; }
}
.bc250-panel .bc250-profile-editor, .bc250-panel .bc250-compact-section {
  margin: 6px 0 12px;
}
.bc250-panel .bc250-game-details { overflow-wrap: anywhere; white-space: pre-wrap; margin: 7px 0; }
.bc250-panel .bc250-profile-actions { margin-top: 8px; }
.bc250-panel .bc250-settings-section + .bc250-settings-section {
  border-top: 1px solid var(--bc250-divider);
  margin-top: 10px;
  padding-top: 7px;
}
.bc250-panel .bc250-settings-section h3 {
  color: var(--bc250-secondary);
  font-size: 13px;
  font-weight: 600;
  padding: 4px 8px;
}
.bc250-panel .bc250-segments { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px; margin: 5px 0 12px; }
.bc250-panel .bc250-segments .bc250-button { padding: 5px; }
.bc250-panel .bc250-segments[data-count="2"] { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.bc250-panel .bc250-segments[data-count="3"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
@container (max-width: 300px) {
  .bc250-panel .bc250-segments[data-count="4"] { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.bc250-panel .bc250-callout {
  border-top: 1px solid var(--bc250-divider);
  margin: 8px 0;
  padding: 4px 0;
}
.bc250-panel .bc250-back { color: var(--bc250-secondary); margin-bottom: 4px; }

.bc250-panel h2, .bc250-panel h3, .bc250-dialog h2 {
  font-size: 16px;
  font-weight: 600;
  line-height: 1.25;
  margin: 0;
  min-width: 0;
  overflow-wrap: anywhere;
}
.bc250-panel .bc250-heading {
  align-items: baseline;
  border-bottom: 1px solid var(--bc250-divider);
  display: flex;
  gap: 10px;
  justify-content: space-between;
  margin: 8px 0 4px;
  padding: 4px 8px 7px;
}
.bc250-panel .bc250-button, .bc250-dialog .bc250-button {
  box-sizing: border-box;
  font-size: 14px;
  line-height: 1.3;
  min-height: 38px;
  min-width: 0;
  overflow-wrap: anywhere;
  white-space: normal;
}
.bc250-panel .bc250-button:focus-visible, .bc250-dialog .bc250-button:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: -2px;
}
.bc250-panel .bc250-list-button, .bc250-dialog .bc250-list-button {
  align-items: center;
  color: inherit;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 8px;
  padding: 9px 8px;
  text-align: start;
  width: 100%;
}
.bc250-panel .bc250-list-button:not(.bc250-menu-button), .bc250-dialog .bc250-list-button {
  background: transparent;
  border: 0;
  border-radius: 0;
}
.bc250-panel .bc250-list-button:hover, .bc250-dialog .bc250-list-button:hover { background: rgba(235, 244, 255, .1); }
.bc250-panel .bc250-button[data-bc250-focused="true"], .bc250-dialog .bc250-button[data-bc250-focused="true"] {
  background: rgba(235, 244, 255, .14);
  outline: 2px solid #e8f3ff;
  outline-offset: -2px;
}
.bc250-panel .bc250-list-button > span, .bc250-dialog .bc250-list-button > span { min-width: 0; }
.bc250-panel .bc250-row-end, .bc250-dialog .bc250-row-end { display: flex; align-items: center; gap: 8px; text-align: end; }
.bc250-panel .bc250-row-end > small, .bc250-dialog .bc250-row-end > small { max-width: min(132px, 35vw); }
.bc250-panel .bc250-button[aria-current="true"], .bc250-dialog .bc250-button[aria-current="true"],
.bc250-panel .bc250-primary, .bc250-dialog .bc250-primary {
  background: var(--bc250-wash);
  border-bottom-color: var(--bc250-accent);
}
.bc250-panel .bc250-button[aria-current="true"] .bc250-row-end, .bc250-dialog .bc250-button[aria-current="true"] .bc250-row-end { color: var(--bc250-accent); }
.bc250-swatch { display: inline-block; width: .72em; height: .72em; border: 1px solid rgba(255, 255, 255, .26); border-radius: 50%; margin-inline-end: 7px; }

.bc250-panel .bc250-list-button small, .bc250-dialog .bc250-list-button small { font-size: 12px; opacity: .83; overflow-wrap: anywhere; }
.bc250-panel .bc250-list-button small.bc250-description, .bc250-dialog .bc250-list-button small.bc250-description { display: block; margin-top: 2px; }
.bc250-panel .bc250-list-button[aria-expanded="true"], .bc250-dialog .bc250-list-button[aria-expanded="true"] { font-weight: 600; }
.bc250-panel .bc250-expand, .bc250-dialog .bc250-expand { flex: none; opacity: .72; }
.bc250-panel .bc250-actions, .bc250-dialog .bc250-actions {
  display: flex;
  gap: 8px;
  width: 100%;
}
.bc250-panel .bc250-actions > *, .bc250-dialog .bc250-actions > * { flex: 1; }
.bc250-panel .bc250-reading {
  border-bottom: 1px solid var(--bc250-divider);
  display: flex;
  font-size: 13px;
  gap: 10px;
  justify-content: space-between;
  padding: 6px 2px;
}
.bc250-panel .bc250-reading > :first-child { color: var(--bc250-secondary); }
.bc250-panel .bc250-reading > :last-child { font-variant-numeric: tabular-nums; text-align: end; }
.bc250-panel .bc250-reading > * { min-width: 0; overflow-wrap: anywhere; }
.bc250-panel .bc250-layout-control {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(115px, 52%);
  align-items: center;
  gap: 6px;
  margin: 3px 0 8px;
  font-size: 13px;
}
.bc250-panel .bc250-layout-control .bc250-segments { margin: 0; }
.bc250-panel .bc250-layout-control > span { overflow-wrap: anywhere; }
.bc250-panel .bc250-sensor-readings[data-layout="grid"] {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 4px 8px;
  min-width: 0;
}
.bc250-panel .bc250-sensor-readings[data-layout="grid"] .bc250-reading {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-content: start;
  gap: 2px;
  padding: 5px 4px;
}
.bc250-panel .bc250-sensor-readings[data-layout="grid"] .bc250-reading > :last-child { text-align: start; }
.bc250-panel .bc250-usage { padding-bottom: 8px; }
.bc250-panel .bc250-usage .bc250-reading { border: 0; }
.bc250-panel .bc250-meter { height: 4px; margin: 0 2px; background: #32414d; }
.bc250-panel .bc250-meter span { height: 100%; display: block; }
.bc250-panel .bc250-note, .bc250-dialog .bc250-note {
  color: var(--bc250-secondary);
  font-size: 13px;
  line-height: 1.4;
  margin: 6px 2px;
  overflow-wrap: anywhere;
}
.bc250-panel .bc250-drawer, .bc250-dialog .bc250-drawer {
  margin: 6px 0 10px;
  padding: 2px 2px 2px 10px;
  border-left: 2px solid rgba(235, 244, 255, .12);
}
.bc250-dialog { display: flex; flex-direction: column; gap: 12px; max-width: 520px; }
.bc250-panel.bc250-cu { container-type: normal; padding: 4px 12px 16px; }
.bc250-cu .bc250-heading { border-inline-start: 0; margin: 10px 0 4px; padding: 0 2px 7px; }
.bc250-cu .bc250-actions { gap: 6px; }
.bc250-panel.bc250-cu .bc250-back { margin-bottom: 4px; }
/* Match all action buttons and the Back button with the rest of the plugin.
   The CU topology grid itself keeps its own dedicated styling untouched. */
:is(.bc250-panel, .bc250-dialog) .bc250-button {
  position: relative;
  inset: auto;
  display: grid;
  align-items: center;
  min-width: 0;
  width: 100%;
  max-width: 100%;
  min-height: 34px;
  height: auto;
  max-height: none;
  padding: 6px 9px;
  margin: 0;
  border: 1px solid transparent;
  border-radius: 3px;
  background: #2b333d;
  color: var(--bc250-foreground);
  font-size: 13px;
  line-height: 1.3;
  overflow-wrap: anywhere;
  white-space: normal;
  text-align: center;
  transform: none;
}
:is(.bc250-panel, .bc250-dialog) .bc250-button.bc250-list-button {
  grid-template-columns: minmax(0, 1fr) fit-content(43%);
  text-align: start;
}
:is(.bc250-panel, .bc250-dialog) .bc250-list-button:not(.bc250-menu-button) {
  background: transparent;
}
:is(.bc250-panel, .bc250-dialog) .bc250-button:hover { background: #343f4b; }
:is(.bc250-panel, .bc250-dialog) .bc250-button > * { min-width: 0; max-width: 100%; }
:is(.bc250-panel, .bc250-dialog) .bc250-row-end > small { max-width: 100%; min-width: 0; }
:is(.bc250-panel, .bc250-dialog) .bc250-actions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 126px), 1fr));
  gap: 6px;
  margin-top: 8px;
  min-width: 0;
  align-items: stretch;
}
:is(.bc250-panel, .bc250-dialog) .bc250-actions > * { min-width: 0; height: 100%; }
:is(.bc250-panel, .bc250-dialog) .bc250-actions > .bc250-action-full { grid-column: 1 / -1; }
:is(.bc250-panel, .bc250-dialog) .bc250-list-button:is(.bc250-disclosure-button, [aria-expanded]) {
  background: #2b333d;
  border: 1px solid rgba(235, 244, 255, .1);
  border-radius: 3px;
  padding: 7px 10px;
  margin-top: 6px;
  margin-bottom: 2px;
}
:is(.bc250-panel, .bc250-dialog) .bc250-list-button:is(.bc250-disclosure-button, [aria-expanded]):hover {
  background: #343f4b;
}
.bc250-panel .bc250-freq-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
  margin-top: 6px;
}
.bc250-panel .bc250-freq-grid > :last-child:nth-child(odd) {
  grid-column: 1 / -1;
}
.bc250-panel .bc250-button.bc250-freq-tile {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
  min-height: 44px;
  padding: 6px 8px;
  text-align: center;
  background: #232a33;
  border: 1px solid rgba(235, 244, 255, .08);
}
.bc250-panel .bc250-button.bc250-freq-tile:hover { background: #2e3844; }
.bc250-panel .bc250-button.bc250-freq-tile[aria-current="true"] {
  background: var(--bc250-wash);
  border-color: var(--bc250-accent);
  color: var(--bc250-accent);
}
.bc250-panel .bc250-button.bc250-freq-tile small { font-size: 11px; opacity: .78; }
.bc250-panel .bc250-button.bc250-menu-start { margin-top: 4px; }
:is(.bc250-panel, .bc250-dialog) .bc250-button[aria-checked="true"] .bc250-row-end {
  color: var(--bc250-accent);
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch {
  position: relative;
  display: inline-flex;
  align-items: center;
  width: 34px;
  height: 18px;
  border-radius: 999px;
  background: #3a4450;
  border: 1px solid rgba(235, 244, 255, .14);
  flex: 0 0 auto;
  transition: background .14s ease, border-color .14s ease;
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch[data-checked="true"] {
  background: var(--bc250-accent);
  border-color: var(--bc250-accent);
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch[data-checked="true"][data-danger="true"] {
  background: #e6bd70;
  border-color: #e6bd70;
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch-thumb {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #f3f7fb;
  transform: translateX(2px);
  transition: transform .14s ease;
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch[data-checked="true"] .bc250-switch-thumb {
  transform: translateX(18px);
  background: #141920;
}
.bc250-panel .bc250-button.bc250-nudge { padding-inline: 0; text-align: center; }
.bc250-panel .bc250-slider { min-width: 0; max-width: 100%; margin: 4px 0; }
.bc250-panel, .bc250-dialog { color: var(--bc250-foreground); }
.bc250-panel .bc250-button[aria-current="true"], .bc250-dialog .bc250-button[aria-current="true"],
.bc250-panel .bc250-button.bc250-primary, .bc250-dialog .bc250-button.bc250-primary {
  background: var(--bc250-wash);
  color: var(--bc250-accent);
}
.bc250-panel .bc250-button:is(:focus-visible, [data-bc250-focused="true"]),
.bc250-dialog .bc250-button:is(:focus-visible, [data-bc250-focused="true"]) {
  background: var(--bc250-focus-fill);
  color: var(--bc250-foreground);
  outline: 1px solid var(--bc250-focus);
  outline-offset: -1px;
}
.bc250-panel .bc250-button:disabled, .bc250-dialog .bc250-button:disabled { opacity: .58; }
.bc250-panel .bc250-fan-channel { border-bottom: 1px solid var(--bc250-divider); padding: 3px 4px; }
.bc250-panel .bc250-fan-channel .bc250-reading { border-bottom: 0; padding-bottom: 2px; }
.bc250-panel .bc250-fan-channel .bc250-note { margin: 2px 2px 6px; }
.bc250-dialog .bc250-dialog-header {
  border-bottom: 1px solid var(--bc250-divider);
  padding: 2px 0 7px;
}
.bc250-dialog .bc250-dialog-header > span { color: var(--bc250-secondary); font-size: 13px; }
.bc250-dialog .bc250-dialog-header > :last-child { margin: 4px 0 0; overflow-wrap: anywhere; }
.bc250-dialog .bc250-dialog-body { max-height: min(50vh, 420px); overflow-y: auto; overscroll-behavior: contain; padding: 0 6px 3px 0; scrollbar-width: thin; }
`;
function accentStyle(accent) {
    return { "--bc250-accent": accent.focus, "--bc250-wash": accent.focus_soft };
}
function PanelStyles() {
    return SP_JSX.jsx("style", { children: styles });
}
const KeepNativeFocus = SP_REACT.createContext(false);
function PadButton({ children, disabled = false, onActivate, style, preferredFocus = false, label, row = false, expanded, current, focusOnMount, primary, className, checked }) {
    // Some Steam input paths dispatch both OK and click for the same press.
    const keepSteamFocus = SP_REACT.useContext(KeepNativeFocus);
    const lastActivation = SP_REACT.useRef(-Infinity);
    const ref = SP_REACT.useRef(null);
    const [gamepadFocused, setGamepadFocused] = SP_REACT.useState(false);
    SP_REACT.useEffect(() => {
        if (!focusOnMount)
            return;
        const frame = requestAnimationFrame(() => ref.current?.focus());
        return () => cancelAnimationFrame(frame);
    }, [focusOnMount]);
    const activate = () => {
        const now = performance.now();
        if (disabled || now - lastActivation.current < 180)
            return;
        lastActivation.current = now;
        onActivate();
    };
    return SP_JSX.jsx(DFL.Button, { className: ["bc250-button", row && "bc250-list-button", primary && "bc250-primary", className].filter(Boolean).join(" "), ref: ref, "data-bc250-focused": gamepadFocused || undefined, onGamepadFocus: () => setGamepadFocused(true), onGamepadBlur: () => setGamepadFocused(false), "aria-label": label, "aria-expanded": expanded, "aria-current": current || undefined, ...(checked === undefined ? {} : { role: "switch", "aria-checked": checked }), disabled: disabled, focusable: !disabled, preferredFocus: preferredFocus, noFocusRing: !keepSteamFocus, onClick: activate, onOKButton: activate, style: style, children: children });
}
function ListButton({ label, detail, value, current, warning, expanded, swatch, icon, control, ...button }) {
    return SP_JSX.jsxs(PadButton, { row: true, expanded: expanded, current: current, ...button, children: [icon ? SP_JSX.jsxs("span", { className: "bc250-label", children: [SP_JSX.jsx("span", { "aria-hidden": "true", className: "bc250-icon", children: icon }), SP_JSX.jsxs("span", { children: [label, detail ? SP_JSX.jsx("small", { className: "bc250-description", children: detail }) : null] })] }) : SP_JSX.jsxs("span", { children: [swatch ? SP_JSX.jsx("i", { className: "bc250-swatch", style: { backgroundColor: swatch }, "aria-hidden": "true" }) : null, label, detail ? SP_JSX.jsx("small", { className: "bc250-description", children: detail }) : null] }), value || control || expanded !== undefined ? SP_JSX.jsxs("span", { className: "bc250-row-end", children: [value ? SP_JSX.jsx("small", { style: warning ? { color: "#e6bd70" } : undefined, children: value }) : null, control, expanded !== undefined ? SP_JSX.jsx("span", { className: "bc250-expand", "aria-hidden": "true", children: expanded ? "▴" : "▾" }) : null] }) : null] });
}
function SectionTabs({ label, items, value, onChange }) {
    return SP_JSX.jsx(DFL.Focusable, { className: "bc250-segments", "data-count": items.length, "flow-children": "grid", "aria-label": label, navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, children: items.map((item) => SP_JSX.jsx(PadButton, { current: item.key === value, preferredFocus: item.key === value, onActivate: () => onChange(item.key), children: SP_JSX.jsxs("span", { className: "bc250-label", children: [item.icon ? SP_JSX.jsx("span", { "aria-hidden": "true", className: "bc250-icon", children: item.icon }) : null, SP_JSX.jsx("span", { children: item.label })] }) }, item.key)) });
}
function Reading({ label, value, tone }) {
    return SP_JSX.jsxs("div", { className: "bc250-reading", children: [SP_JSX.jsx("span", { children: label }), SP_JSX.jsx("span", { style: { color: tone }, children: value })] });
}
function Choice({ label, description, options, value, disabled, onChange, focusOnMount }) {
    // Keep choices inside QAM's focus tree. Popup menus can lose the A
    // callback or return focus to another plugin on some Steam clients.
    const [open, setOpen] = SP_REACT.useState(false);
    const [returnFocus, setReturnFocus] = SP_REACT.useState(false);
    const expanded = open && !disabled && options.length > 0;
    const selected = options.find((option) => option.key === value);
    const entryKey = selected?.key ?? options[0]?.key;
    const close = () => {
        setOpen(false);
        setReturnFocus(true);
    };
    return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: expanded ? (event) => {
            event.preventDefault();
            event.stopPropagation();
            close();
        } : undefined, children: [SP_JSX.jsx(ListButton, { label: label, detail: description, value: selected?.label ?? "—", swatch: selected?.swatch, expanded: expanded, disabled: disabled || !options.length, focusOnMount: (returnFocus || Boolean(focusOnMount)) && !expanded && !disabled, onActivate: () => {
                    setReturnFocus(false);
                    setOpen(!open);
                } }), expanded ? SP_JSX.jsx(DFL.Focusable, { className: "bc250-drawer", "flow-children": "down", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, children: options.map(({ key, label, swatch }) => SP_JSX.jsx(ListButton, { label: label, swatch: swatch, current: key === value, focusOnMount: key === entryKey, preferredFocus: key === entryKey, onActivate: () => {
                        close();
                        if (key !== value)
                            onChange(key);
                    } }, key)) }) : null] });
}
function SwitchRow({ label, description, checked, disabled, danger, onChange }) {
    return SP_JSX.jsx(ListButton, { label: label, detail: description, checked: checked, warning: danger, disabled: disabled, control: SP_JSX.jsx("span", { className: "bc250-switch", "data-checked": checked || undefined, "data-danger": danger || undefined, "aria-hidden": "true", children: SP_JSX.jsx("span", { className: "bc250-switch-thumb" }) }), onActivate: () => onChange(!checked) });
}
function Action({ label, disabled, primary, danger, fullWidth, onActivate, focusOnMount }) {
    return SP_JSX.jsx(PadButton, { disabled: disabled, onActivate: onActivate, focusOnMount: focusOnMount, primary: primary && !danger, className: fullWidth ? "bc250-action-full" : undefined, style: {
            fontWeight: primary ? 600 : undefined,
            color: danger ? "#ffaaa6" : undefined,
        }, children: label });
}
function ActionRow({ children, marginBottom = 0 }) {
    const keepSteamFocus = SP_REACT.useContext(KeepNativeFocus);
    return SP_JSX.jsx(DFL.Focusable, { "flow-children": keepSteamFocus ? "row" : "grid", className: "bc250-actions", style: { marginBottom }, children: children });
}

const tokens = {
    colors: {
        panel_raised: "#242424",
        border: "#343434",
        border_soft: "#292929",
        text: "#F2F2F2",
        muted: "#B4B4B4",
        subtle: "#8E8E8E",
        disabled_text: "#707070",
        // Pending / needs-attention. Deliberately not orange — see note above.
        // selection_border is now used exclusively for the CU grid's pending
        // indicator (see index.tsx CuEditor), so it shares this value.
        amber: "#E0A83E",
        amber_soft: "#3A2E12",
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
var backendFailed$7 = "Das Plugin-Backend hatte einen unerwarteten Fehler.";
var board$7 = "Board";
var boardSetup$7 = "Board-Einrichtung";
var bootAfterRestart$7 = "Wirksam nach dem Neustart.";
var bootCh7218Fix$7 = "Schwarzen Bildschirm am CH7218 beheben";
var bootCh7218Vrr$7 = "VRR am CH7218 erzwingen";
var bootCuWarning$7 = "Deaktiviere zuerst den Dienst CU Live Manager. Verwende die Option nur, wenn die Platine mit 40 Compute Units stabil läuft.";
var bootDisableHdmi21$7 = "HDMI 2.1 und DSC deaktivieren";
var bootDisableMitigations$7 = "CPU-Sicherheitsmaßnahmen deaktivieren";
var bootDisableRelink$7 = "Bildwiederherstellung deaktivieren";
var bootDisableSmt$7 = "SMT deaktivieren";
var bootDistro$7 = "Distribution";
var bootDynamicUma$7 = "Dynamisches UMA";
var bootDynamicUmaOptout$7 = "512-MiB-Dynamic-UMA-Patch deaktivieren";
var bootExternal$7 = "Außerhalb von Control Center festgelegt";
var bootForceDsc$7 = "DSC am VMM7100 erzwingen";
var bootGddr6$7 = "GDDR6-Sensor beim Start laden";
var bootGddr6Warning$7 = "Der GDDR6-Sensor teilt sich die SMU-Mailbox mit Cyan, wenn Cyan im SMU-Modus läuft.";
var bootHdr10$7 = "Feste HDR10+-Nutzdaten (experimentell)";
var bootHdrFormat$7 = "54 Hexadezimalziffern, beginnend mit 8b8490.";
var bootIntelIommu$7 = "Intel-IOMMU-Parameter (Anti-Cheat / EAC)";
var bootIntelIommuWarning$7 = "Setzt intel_iommu=on in der Kernel-Befehlszeile. AMD-Hardware ignoriert diesen Parameter, aber Easy Anti-Cheat (wie Fortnite) verlangt ihn beim Systemstart. Die Änderung gilt nach dem Neustart und kann im Control Center rückgängig gemacht werden.";
var bootInvalidValue$7 = "Überprüfe das Parameterformat.";
var bootIommu$7 = "Strikter IOMMU-Modus (Anti-Cheat / EAC)";
var bootIommuWarning$7 = "Setzt iommu.passthrough=0 in der Kernel-Befehlszeile, erforderlich für Easy Anti-Cheat (wie Fortnite) unter Linux. Stelle sicher, dass Ciphays IOMMU-GPU-Fix installiert ist, damit die BC-250-GPU im Modus identity bleibt. Die Änderung gilt nach dem Neustart und kann im Control Center rückgängig gemacht werden.";
var bootIsUnsupported$7 = "Im laufenden Kernel nicht verfügbar";
var bootKexec$7 = "kexec beim Start deaktivieren (Anti-Cheat / EAC)";
var bootKexecWarning$7 = "Setzt sysctl.kernel.kexec_load_disabled=1 in der Kernel-Befehlszeile, sodass der laufende Kernel nicht über kexec ersetzt werden kann. Erforderlich für Easy Anti-Cheat (z. B. Fortnite) unter Linux. Die Änderung gilt nach einem Neustart und kann über Control Center rückgängig gemacht werden.";
var bootLoader$7 = "Bootloader";
var bootLoading$7 = "Startoptionen werden geprüft…";
var bootLockdown$7 = "Kernel-Lockdown · integrity (Anti-Cheat / EAC)";
var bootLockdownWarning$7 = "Setzt lockdown=integrity in der Kernel-Befehlszeile, um unsignierte Kernel-Änderungen zu blockieren; erforderlich für Easy Anti-Cheat (wie Fortnite) unter Linux. Hinweis: Solange aktiv, sind direkte flashrom-Schreibvorgänge bis zur Deaktivierung gesperrt. Die Änderung gilt nach dem Neustart und kann im Control Center rückgängig gemacht werden.";
var bootLsm$7 = "BPF-LSM-Stack (Ubuntu 26.04 oder älter · EAC)";
var bootLsmWarning$7 = "Setzt lsm=landlock,lockdown,yama,integrity,apparmor,bpf in der Kernel-Befehlszeile. Easy Anti-Cheat Linux v2 verlangt dies unter Ubuntu 26.04 oder älter zusammen mit lockdown=integrity, iommu.passthrough=0 und sysctl.kernel.kexec_load_disabled=1. Die Änderung gilt nach dem Neustart und kann im Control Center wiederhergestellt werden.";
var bootMastag$7 = "Optionen des MastaG-Kernels";
var bootMitigationsWarning$7 = "Das Deaktivieren der Maßnahmen verringert den Schutz vor Prozessor-Schwachstellen.";
var bootMuteMessages$7 = "Startmeldungen ausblenden";
var bootNonHws$7 = "GPU-Scheduler ohne HWS verwenden";
var bootNvmePollQueues$7 = "NVMe-Polling-Warteschlangen (S3-Ruhezustand)";
var bootParameters$7 = "Startparameter";
var bootPendingRestart$7 = "Neustart ausstehend";
var bootRecheck$7 = "Startoptionen aktualisieren";
var bootRelink$7 = "Bild beim Start wiederherstellen";
var bootRestoreDefault$7 = "Standard wiederherstellen";
var bootSmtLive$7 = "SMT jetzt (aktuelle Sitzung)";
var bootSmtLiveNote$7 = "Schaltet Simultaneous Multithreading sofort ohne Neustart um; wird beim nächsten Start zurückgesetzt.";
var bootSmuGuard$7 = "SMU beim Start schützen";
var bootUnlockCu$7 = "40 Compute Units freischalten";
var bootUnsupported$7 = "Diese Startkonfiguration wird hier nicht unterstützt. Prüfe die Startoptionen im Desktop-Modus.";
var bootWgpFormat$7 = "Vier Hexadezimalmasken, z. B. 0x1,0x1,0x1,0x1.";
var bootWgpMask$7 = "Selektive CU-Maske";
var busyAction$7 = "Warten Sie, bis der aktuelle Vorgang abgeschlossen ist, aktualisieren Sie ihn und versuchen Sie es einmal erneut.";
var busyCause$7 = "Eine frühere Presse, ein Desktop-Workflow oder ein externes Toolkit hält die Hardware-Sperre weiterhin aufrecht.";
var busyFailed$7 = "Ein weiterer BC250-Vorgang wird noch ausgeführt.";
var cancel$7 = "Abbrechen";
var channel$7 = "PWM-Kanal";
var close$7 = "Entlassen";
var communityAppliedAll$7 = "Die Community-Konfiguration für {game} wurde angewendet.";
var communityAppliedLaunch$7 = "Die Steam-Startoptionen für dieses Spiel wurden aktualisiert.";
var communityAppliedProton$7 = "Proton wurde auf {tool} gesetzt.";
var communityAppliedRadv$7 = "RADV-Anpassung in ~/.drirc aktiv";
var communityApplyAll$7 = "Apply fix";
var communityApplyLaunch$7 = "Apply launch";
var communityApplyProton$7 = "Set Proton";
var communityBackToList$7 = "All games";
var communityFrameGen$7 = "Frame Gen";
var communityFrameGenOn$7 = "An";
var communityMastagHint$7 = "MastaG Proton wendet passende Einstellungen beim Spielstart automatisch an.";
var communityMastagTitle$7 = "Vorgabe für MastaG Proton";
var communityModeAll$7 = "All";
var communityModeAuto$7 = "Auto";
var communityModeMatching$7 = "Match";
var communityModeOff$7 = "Off";
var communityNoCompatibleInstalled$7 = "Keines der installierten Steam-Spiele ist derzeit in diesen Katalogen enthalten.";
var communityOverlayChoice$7 = "Overlay-Auswahl beibehalten";
var communityPresets$7 = "Community presets";
var communityPresetsEmpty$7 = "Keine Community-Vorgabe für dieses Spiel gefunden.";
var communityPresetsNotLoaded$7 = "Die Kataloge wurden noch nicht geladen. Aktualisiere sie, um die Vorgaben von MastaG und der Community zu prüfen.";
var communityPresetsPartial$7 = "Teilweise fehlgeschlagen: {sources}. Die zwischengespeicherten Daten bleiben erhalten.";
var communityPresetsRefresh$7 = "Refresh catalogs";
var communityPresetsRefreshing$7 = "Refreshing…";
var communityPresetsUpdated$7 = "Catalogs updated.";
var communityRestore$7 = "Reset fix";
var communityRestored$7 = "Die Community-Einstellungen für dieses Spiel wurden zurückgesetzt.";
var communitySelectInstalled$7 = "Kompatible installierte Spiele";
var communitySteamApiUnavailable$7 = "Die Steam-Schnittstelle ist hier nicht verfügbar. Die RADV-Regel ist gespeichert. Wende die Steam-Optionen im Desktopmodus an.";
var communityUpscaler$7 = "Upscaler";
var compatApply$7 = "Kompatibilität anwenden";
var compatConfirm$7 = "Cyan wird neu gestartet, um dies zu übernehmen. Hat es geantwortet, wird Ihr aktueller Frequenzbereich wiederhergestellt.";
var compatFixFrequency$7 = "Frequenzen korrigieren";
var compatFixMetrics$7 = "Metriken korrigieren";
var compatHint$7 = "Ändern Sie dies nur, wenn die obigen Werte falsch aussehen.";
var compatNeedsCyan$7 = "Installiere Cyan (oder stoppe Oberon) im Desktop-Modus, um dies zu ändern.";
var compatProcessWarning$7 = "Die Messung process geht jede offene Datei jedes Programms durch. Solange ein Spiel läuft, antwortet Cyan nicht mehr: Bereich, +2000-MHz-Punkte und Spannungslabor funktionieren erst wieder, wenn das Spiel beendet ist. busy-flag ist die Voreinstellung.";
var compatSetMethod$7 = "Governor-Methode";
var compatStaged$7 = "Cyan läuft nicht: Die Änderung wird gespeichert und Cyan damit neu gestartet (falls aktiviert) oder beim nächsten Start verwendet.";
var compatTemperature$7 = "Temperaturmessung";
var compatTitle$7 = "Kompatibilität";
var compatUsage$7 = "Auslastungsmessung";
var compute$7 = "RECHENEINHEITEN";
var contextAction$7 = "Verwenden Sie auf diesem System das BC250 Control Center im Desktop-Modus.";
var contextFailed$7 = "Dieses System kann den Schnellzugriff nicht ausführen.";
var controller$7 = "Controller";
var copied$7 = "Details kopiert";
var copyDetails$7 = "Details kopieren";
var copyFailed$7 = "Kopieren ist hier nicht verfügbar";
var couchApply$7 = "Profil anwenden";
var couchMemoryTitle$7 = "Couch 250 Speicherprofile";
var couchRestore$7 = "Vorherige Einstellungen wiederherstellen";
var cpuApplyAuto$7 = "OC anwenden · automatische Skalierung";
var cpuApplyManual$7 = "OC anwenden · manuelle Skalierung";
var cpuApplying$7 = "Anwenden der CPU-Übertaktung";
var cpuCause$7 = "Der Detektor, die Belastungsabhängigkeit, der SMU-Helfer oder das ausgewählte Profil wurden nicht sicher abgeschlossen.";
var cpuCoreLabel$7 = "Kern";
var cpuCoreLocked$7 = "Gesperrt";
var cpuCoresSummary$7 = "{active}/{total} Kerne · {threads} Threads";
var cpuDetectHelp$7 = "Kalibriert unter Last und wendet das exakte Ergebnis an";
var cpuDetected$7 = "Erkannte Konfiguration";
var cpuEstimatedVid$7 = "Geschätzte VID";
var cpuFrequency$7 = "Zielfrequenz";
var cpuGuidance$7 = "Überprüfen Sie das validierte Profil im Desktop-Modus.";
var cpuHelperUnavailable$7 = "Der geschützte CPU-Helper ist nicht verfügbar.";
var cpuLiveClock$7 = "Live-Frequenz";
var cpuManual$7 = "Manuelle Skala";
var cpuManualHelp$7 = "Erfordert eine automatische Erkennung bei dieser Frequenz";
var cpuModeBoot$7 = "Startdienst";
var cpuMonitorApplying$7 = "Bitte warten: Der CPU-Overclock auf {target} MHz wird angewendet und unter Last getestet. Behalte die Temperaturen im Blick.";
var cpuNeedsDetection$7 = "Führen Sie eine temporäre Erkennung durch, bevor Sie ein Profil anwenden oder speichern.";
var cpuNow$7 = "Aktueller Takt";
var cpuOcTitle$7 = "Übertaktung";
var cpuOnBoot$7 = "Beim Start angewendet";
var cpuOperationFailed$7 = "Der CPU-Vorgang ist fehlgeschlagen.";
var cpuPleaseWait$7 = "Bitte warten · der Test läuft";
var cpuPresetBoardAverage$7 = "Board-Durchschnitt";
var cpuPresetMidPoint$7 = "Mittelwert";
var cpuPresetSafeMaximum$7 = "Sicheres Maximum";
var cpuScale$7 = "SMU-Skala";
var cpuServiceAction$7 = "Installieren Sie ihn erst, nachdem das genaue Profil in diesem Start seinen Live-Test bestanden hat.";
var cpuServiceFailed$7 = "Der CPU-Startdienst hat sich nicht geändert.";
var cpuStatusUnavailable$7 = "Der geschützte CPU-Status konnte nicht gelesen werden.";
var cpuTarget$7 = "Ziel";
var cpuTemperature$7 = "Temperatur";
var cpuThermalLimit$7 = "Temperaturgrenze";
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
var cuKernelAction$7 = "Schalten Sie die Kernel-CU-Freischaltung im Desktop-Modus aus, um das Routing hier zu ändern.";
var cuKernelFailed$7 = "Der Kernel verwaltet die Compute Units.";
var cuKernelManaged$7 = "Der BC-250-Kernel verwaltet die Compute Units (bc250_cc_write_mode=3) und hat beim Start alle freigeschaltet. Dieser Tab ist schreibgeschützt; schalte die Kernel-CU-Freischaltung im Desktop-Modus ab, um das Routing zu ändern.";
var cuOperationFailed$7 = "Der CU-Vorgang ist fehlgeschlagen.";
var current$7 = "AKTUELL";
var desktopCode$7 = "Desktop-Code";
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
var exitStatus$7 = "Exit-Status";
var external$7 = "Topologie außerhalb des Schnellzugriffs geändert.";
var fan$7 = "VENTILATOR";
var fanBalanced$7 = "Ausgewogen";
var fanBoost$7 = "Verstärkt";
var fanCause$7 = "Der NCT-Treiber, die hwmon-Route, der PWM-Kanal oder das Schreib-Rücklesen sind nicht verfügbar.";
var fanCurvePoints$7 = "Kurve · {count} Punkte";
var fanDeckyOverride$7 = "Vorübergehende Decky-Steuerung";
var fanDesktopControl$7 = "Desktop-Steuerung aktiv";
var fanDesktopOverride$7 = "Manuell am Desktop geändert";
var fanDesktopPresets$7 = "Desktop-Profile";
var fanExternalAction$7 = "Holen Sie sich zuerst auf der Lüfter-Seite des Desktops die Kontrolle zurück.";
var fanExternalFailed$7 = "Der Lüfter ist an ein anderes Programm übergeben.";
var fanGuidance$7 = "Setzen Sie den Kanal wieder auf „Automatisch“ und versuchen Sie es erneut.";
var fanHottest$7 = "Heißester Sensor";
var fanLivePresets$7 = "Temporäre Profile";
var fanManualControl$7 = "Manuelle PWM-Steuerung";
var fanManualShort$7 = "PWM manuell";
var fanModeCurve$7 = "Kurve";
var fanModeFirmware$7 = "BIOS";
var fanModeFixed$7 = "Fest";
var fanModeMix$7 = "Mischung";
var fanOperationFailed$7 = "Der Lüfterbetrieb ist fehlgeschlagen.";
var fanOverview$7 = "Übersicht";
var fanPresets$7 = "Voreinstellungen";
var fanPresetsHint$7 = "Jede Voreinstellung setzt die aktiven Systemlüfter gemeinsam, nie PWM2 oder einen als Pumpe markierten Anschluss. Drehzahlen beginnen bei 20 %.";
var fanPump$7 = "Pumpe";
var fanPumpFloor$7 = "Dieser Anschluss treibt eine Pumpe: sie läuft nie unter 30 %.";
var fanPwmChannel$7 = "Lüfteranschlüsse";
var fanQuiet$7 = "Leise";
var fanResume$7 = "Lüfterdienst fortsetzen";
var fanRpmObserved$7 = "RPMbeobachtet";
var fanServiceDrives$7 = "Der Lüfterdienst des Desktops steuert diesen Anschluss. Eine hier gesetzte Drehzahl pausiert ihn, bis du ihn fortsetzt.";
var fanSharedFloor$7 = "Decky setzt feste Profile auf mindestens 20 %.";
var fanStopped$7 = "Lüfter steht";
var fanUnverified$7 = "Verkabelung nicht überprüft";
var fanWiring$7 = "PWM 2 ist der Standardkanal; Überprüfen Sie die Pumpen-/Lüfterverkabelung, bevor Sie eine manuelle Geschwindigkeit anwenden.";
var fans$7 = "Lüfter";
var gameCommunity$7 = "Community";
var gameCpuNote$7 = "Die CPU behält ihre aktuelle Einstellung: Ihr Overclocking gilt erst nach einem Stresstest als verlässlich, der nicht bei jedem Spielstart laufen kann.";
var gameCurrent$7 = "Im Spiel";
var gameNoProfile$7 = "Kein Profil: läuft mit den aktuellen Einstellungen";
var gameNotRunning$7 = "Starte ein Spiel, um ihm ein eigenes GPU- und Lüfterprofil zuzuweisen.";
var gameProfileActive$7 = "AKTIV";
var gameProfileApplied$7 = "Spielprofil angewendet";
var gameProfileNotApplied$7 = "Spielprofil nicht angewendet";
var gameProfileRestored$7 = "Die vorherigen Einstellungen sind zurück";
var gameProfileSave$7 = "Für dieses Spiel speichern";
var gameProfilesAction$7 = "Entfernen Sie ein Spiel, das Sie nicht mehr spielen, und speichern Sie erneut.";
var gameProfilesFailed$7 = "Das spielbezogene Profil wurde nicht gespeichert.";
var gameSavedShort$7 = "Gespeichert";
var gamesEmpty$7 = "Noch keine Spiele gespeichert.";
var gddr6Action$7 = "Er benötigt P3.0-Firmware und einen GPU-Governor, der fertig gestartet ist.";
var gddr6Failed$7 = "Der GDDR6-Temperaturpatch wurde nicht angewendet.";
var gddr6LiveButton$7 = "Live überwachen";
var gddr6LiveLeft$7 = "Live · noch {minutes} Min";
var gddr6Monitoring$7 = "GDDR6-Überwachung";
var gddr6MonitoringHint$7 = "Liest über die SMU die Temperatur jedes Speicherchips, solange sie an ist, höchstens 10 Minuten; danach schaltet sie sich selbst ab, wie in der Desktop-App. Die SMU teilen sich GPU-Governor und CPU-Overclock.";
var gddr6Off$7 = "Überwachung aus";
var gddr6PatchButton$7 = "GDDR6-Patch anwenden (dieser Start)";
var gddr6PatchConfirm$7 = "Schreibt den geprüften bc250-memory-temperature-Patch in die SMU, damit die Speichertemperaturen bis zum nächsten Neustart lesbar sind. Er ist per Reverse Engineering entstanden und laut seinem Autor nicht vollständig verifiziert: ein falscher Zustand könnte den GDDR6-Verkehr stören und Instabilität oder einen Absturz verursachen. Nur für Firmware P3.0; wartet, wenn der GPU-Governor startet.";
var gddr6PatchInactive$7 = "Der GDDR6-Patch ist in diesem Start nicht angewendet.";
var gddr6PatchOk$7 = "Patch anwenden";
var gddr6PatchTitle$7 = "GDDR6-Temperaturpatch anwenden?";
var gddr6Patching$7 = "GDDR6-Patch wird angewendet…";
var gddr6Unavailable$7 = "Nicht erkannt · wende zuerst den SMU-Patch im Desktop-Modus an.";
var governor$7 = "Governor";
var governorConflict$7 = "Cyan und Oberon sind beide aktiv. Stoppen Sie einen im Desktop-Modus.";
var governorMissing$7 = "Aktivieren Sie Cyan oder Oberon im Desktop-Modus.";
var governorService$7 = "Governor-Dienst";
var governorStopped$7 = "Der Governor-Dienst läuft nicht. Unten „Dienst aktivieren“ verwenden.";
var governorUnresponsive$7 = "Cyan antwortet nicht (die Auslastungsmessung \"process\" blockiert ihn bei laufendem Spiel). Bereichssteuerungen schlagen fehl, bis er antwortet; Auslastungsmessung auf busy-flag stellen.";
var gpuAction$7 = "Aktualisieren Sie den GPU-Status und überprüfen Sie den aktiven Gouverneur im Desktop-Modus.";
var gpuActiveRange$7 = "Aktiver Bereich";
var gpuBusyCause$7 = "Die GPU befindet sich nicht im Ruhezustand, der für diese Oberon-Änderung erforderlich ist.";
var gpuBusyFailed$7 = "Die GPU ist nicht im Leerlauf.";
var gpuBusyGuidance$7 = "Warten Sie, bis die GPU wieder auf 1000 MHz zurückkehrt, und versuchen Sie es dann erneut.";
var gpuCause$7 = "Der aktive Gouverneur oder der Live-Hardwarestatus haben die angeforderte Änderung nicht überprüft.";
var gpuConflictFailed$7 = "Cyan und Oberon sind gleichzeitig aktiv.";
var gpuDbusAction$7 = "Lassen Sie im Desktop-Modus einen Regler aktiv und warten Sie, bis für D-Bus Verbunden angezeigt wird.";
var gpuDbusCause$7 = "Cyan ist gestoppt, startet noch, ist falsch konfiguriert oder steht in Konflikt mit Oberon.";
var gpuDbusFailed$7 = "Die GPU-Governor-Steuerelemente sind nicht bereit.";
var gpuDetails$7 = "Details";
var gpuFabricClock$7 = "Fabric-Takt";
var gpuLive$7 = "Live-GPU";
var gpuMemoryClock$7 = "Speichertakt";
var gpuOperationFailed$7 = "Der GPU-Vorgang ist fehlgeschlagen.";
var gpuRangeAction$7 = "Aktualisieren Sie und wählen Sie eines der aktuell angezeigten GPU-Profile oder sicheren Punkte aus.";
var gpuRangeCause$7 = "Der angeforderte Punkt liegt außerhalb der vom aktiven Gouverneur gemeldeten sicheren Tabelle.";
var gpuRangeFailed$7 = "Der ausgewählte GPU-Bereich wird derzeit nicht unterstützt.";
var gpuResets$7 = "GPU-Resets";
var gpuResetsHint$7 = "Das Kernel-Protokoll zeigt, dass die GPU seit dem Start hing. Die Details stehen unter GPU › Details.";
var gpuResetsNone$7 = "Keine seit dem Start";
var gpuServiceAction$7 = "Lassen Sie im Desktop-Modus nur einen Governor aktiviert und prüfen Sie den Status seines Dienstes.";
var gpuServiceFailed$7 = "Der Dienst des GPU-Governors hat sich nicht geändert.";
var gpuSocClock$7 = "SoC-Takt";
var gpuValidatedRange$7 = "Geprüfter Bereich";
var gpuVerifyFailed$7 = "Die GPU hat die Änderung nicht bestätigt.";
var gpuVoltage$7 = "Spannung";
var gpuVoltageFailed$7 = "Die Spannungskurve der GPU wurde nicht geändert.";
var hardwareAction$7 = "Starten Sie mit dem BC250-Kernel neu und prüfen Sie, ob die GPU (1002:13fe) aufgeführt ist.";
var hardwareFailed$7 = "Die BC-250-Hardware wurde nicht erkannt.";
var helperAction$7 = "Installieren Sie das BC250 Control Center im Desktop-Modus neu und reparieren Sie den Schnellzugriff.";
var helperCause$7 = "Der Helfer fehlt, hat den falschen Root-Besitz oder kann von einem anderen Benutzer geändert werden.";
var helperFailed$7 = "Der geschützte BC250-Helper fehlt oder ist unsicher.";
var hide$7 = "Details ausblenden";
var highFrequencyCyanOnly$7 = "Nur verfügbar, wenn der Cyan-Governor aktiv ist.";
var highFrequencyPoints$7 = "TOML-Safe-Points über 2000 MHz";
var highFrequencyPointsHint$7 = "Experimentell. Stabilität nicht garantiert, kann Bildschirm oder System zum Absturz bringen. Dies bearbeitet nur die TOML-Datei; der aktive GPU-Bereich wird nicht geändert.";
var inputVoltage$7 = "Eingang";
var install$7 = "Dienst installieren";
var installExactProfile$7 = "Es wird nur das genaue Profil installiert, das während dieses Startvorgangs angewendet und überprüft wurde.";
var internalAction$7 = "Versuchen Sie es einmal erneut; wiederholt es sich, kopieren Sie die Details für den Support.";
var internalFailed$7 = "Der Helfer wurde unerwartet beendet.";
var keep$7 = "Ziel behalten";
var language$7 = "Sprache";
var launchCoach$7 = "Assistent für den ersten Spielstart";
var launchCoachHint$7 = "Bietet beim ersten Start eines kompatiblen Spiels dessen Konfiguration an.";
var launchCoachNeedsProton$7 = "Wähle ein installiertes MastaG-Proton, um diese Grafikoptionen zu verwenden.";
var launchCoachNext$7 = "Gespeicherte Einstellungen gelten ab dem nächsten Spielstart.";
var layoutGrid$7 = "Raster";
var layoutList$7 = "Liste";
var likelyCause$7 = "Wahrscheinliche Ursache";
var liveRoutingUnchanged$7 = "Das Live-Routing ändert sich nicht.";
var loadingCpu$7 = "CPU-Helfer und Telemetrie werden gelesen…";
var loadingGpu$7 = "GPU-Status wird gelesen…";
var loadingTopology$7 = "WGP-Topologie wird gelesen…";
var manualApplyWarning$7 = "Wie am Desktop unter Last getestet: 100-MHz-Schritte bis zur erkannten Frequenz mit fester Skala (ca. 1–2 Min.). Scheitert ein Schritt, wird das erkannte Profil wiederhergestellt. Temperatur beobachten, bevor der Dienst installiert wird.";
var memory$7 = "SPEICHER";
var memoryAllocation$7 = "Zuweisung";
var memoryAndVideo$7 = "Speicher & Video";
var memoryBackingSwap$7 = "Swap auf Datenträger";
var memoryFree$7 = "Verfügbar";
var memoryMonitoring$7 = "Speicherüberwachung";
var memoryVideo$7 = "Grafik";
var mode$7 = "Modus";
var monitoring$7 = "Überwachung";
var more$7 = "Mehr Frequenzen";
var next$7 = "Nächster Schritt";
var no$7 = "Nein";
var noResponseAction$7 = "Schließen und öffnen Sie den Schnellzugriff erneut; wiederholt es sich, starten Sie Decky Loader neu.";
var noResponseFailed$7 = "Das Plugin-Backend hat nicht geantwortet.";
var oberonBusy$7 = "Warten Sie, bis die GPU wieder auf 1000 MHz zurückkehrt";
var oberonIdle$7 = "Nur Leerlaufwechsel";
var oberonReady$7 = "Bereit zur Veränderung";
var operationInProgress$7 = "Ein Vorgang läuft; der GPU/CU-Status kehrt nach Abschluss zurück.";
var panelAppearance$7 = "Aussehen";
var panelBack$7 = "Zurück";
var panelDefaultMonitor$7 = "Standard-Sensorgruppe";
var panelEntryView$7 = "Schnellzugriff öffnen mit";
var panelHome$7 = "Hauptmenü";
var panelLastView$7 = "Letzte Seite";
var panelMemoryTimeout$7 = "GDDR6-Messdauer";
var panelMinutesLeft$7 = "Noch {minutes} Min.";
var panelQuick$7 = "Schnellzugriff";
var panelResetAppearance$7 = "Aussehen zurücksetzen";
var panelSelected$7 = "Ausgewählt";
var panelSensorGroup$7 = "Sensorgruppe";
var pending$7 = "ausstehend";
var perGameProfiles$7 = "Profile pro Spiel";
var persistent$7 = "Dauerhaft";
var personalization$7 = "Personalisierung";
var power$7 = "STROM";
var privilegeAction$7 = "Starten Sie Decky Loader neu; wiederholt es sich, installieren Sie den Schnellzugriff im Desktop-Modus neu.";
var privilegeFailed$7 = "Der Schnellzugriff läuft nicht mit Root-Rechten.";
var profileBalanced$7 = "Ausgewogen";
var profileBenchmark$7 = "Benchmark";
var profileGaming$7 = "Spielen";
var profileRecovery$7 = "Erholung";
var protocolAction$7 = "Reparieren Sie den Schnellzugriff im Desktop-Modus und starten Sie dann den Decky Loader neu.";
var protocolCause$7 = "Nur ein Teil des BC250 Control Centers wurde aktualisiert, oder Decky ließ einen älteren Plugin-Prozess weiterlaufen.";
var protocolFailed$7 = "Quick Access und sein Helfer sind unterschiedliche Versionen.";
var pythonAction$7 = "Der Helfer benötigt Python 3.11 oder neuer; aktualisieren Sie das System und installieren Sie im Desktop-Modus neu.";
var ramTotal$7 = "RAM gesamt";
var ramUsed$7 = "RAM belegt";
var readOnly$7 = "schreibgeschützt";
var refreshInterval$7 = "Aktualisierungsintervall";
var refreshIntervalHint$7 = "Legt fest, wie oft der Überwachungstab und die GDDR6-Sensoren aktualisiert werden. Die Geschwindigkeit beim Anwenden einer Änderung wird dadurch nicht beeinflusst.";
var remove$7 = "Dienst entfernen";
var removeGame$7 = "Entfernen";
var reportRecorded$7 = "Erfasst am";
var reportTarget$7 = "Aktion / Ziel";
var reportsClear$7 = "Leeren";
var reportsEmpty$7 = "Keine Fehler protokolliert.";
var reportsSend$7 = "Bericht senden";
var reportsSendAll$7 = "Alle senden";
var reportsSent$7 = "Bericht gesendet: {id}";
var reportsTab$7 = "Berichte";
var requestAction$7 = "Schließen und öffnen Sie den Schnellzugriff erneut und wählen Sie einen der angezeigten Werte.";
var requestFailed$7 = "Das Panel hat einen Wert angefordert, der nicht angeboten wird.";
var restartService$7 = "Dienst neu starten";
var restore$7 = "Live-Status wiederherstellen";
var retryGuidance$7 = "Warten Sie einige Sekunden und versuchen Sie es erneut.";
var runAutomaticFirst$7 = "Führen Sie zuerst die automatische Skalierung durch";
var safeCuMinimum$7 = "Der Schnellzugriff hält mindestens 24 CU sicher.";
var safeRange$7 = "validierter Bereich";
var save$7 = "Auswahl speichern";
var savedGames$7 = "Gespeicherte Spiele";
var sensorInventory$7 = "Kernel-Sensorliste";
var sensorLayout$7 = "Sensor-Layout";
var sensorReading$7 = "Sensoren werden gelesen…";
var serviceNotInstalled$7 = "Kein Governor-Dienst installiert. Richten Sie einen im Desktop-Modus ein.";
var serviceRemovedBootProfile$7 = "Der Dienst wird entfernt; Das erkannte Profil bleibt während dieses Startvorgangs verfügbar.";
var serviceRunningBoot$7 = "Läuft · startet beim Booten";
var serviceRunningNoBoot$7 = "Läuft · beim Booten nicht aktiviert";
var serviceStarting$7 = "Startet oder scheitert beim Start · neuer Versuch";
var serviceStopped$7 = "Gestoppt · beim Booten deaktiviert";
var serviceStoppedBoot$7 = "Gestoppt · beim Booten aktiviert";
var settingsTab$7 = "Einstellungen";
var sleepActions$7 = "SCHNELLAKTIONEN";
var sleepDescPause$7 = "Schnellpause: hält das Spiel an (SIGSTOP), schaltet den Ton stumm, versetzt den Fernseher in Standby und drosselt die Lüfter (Temperaturschutz bei 65 °C). Sofort fortsetzen, alle Kerne bleiben verfügbar.";
var sleepDescS3$7 = "ACPI S3 (~10 W): in unter 1 s in Standby, in etwa 6–15 s wieder wach. Spiel und Sitzung bleiben erhalten.";
var sleepDescS4$7 = "S4-Ruhezustand (~5,5 W): speichert den RAM auf dem Laufwerk und schaltet das Gerät aus. Alle freigeschalteten Kerne bleiben erhalten.";
var sleepDiskDesc$7 = "Wähle „Ausschalten“, wenn Lüfter oder LEDs nach dem Ruhezustand im Modus „Plattform“ (ACPI) eingeschaltet bleiben.";
var sleepDiskPlatform$7 = "Plattform";
var sleepDiskShutdown$7 = "Ausschalten";
var sleepDiskStorage$7 = "Auf Laufwerk";
var sleepEightCores$7 = "8 Kerne";
var sleepHibernateDisk$7 = "AUSSCHALTEN NACH S4-RUHEZUSTAND";
var sleepHibernateNow$7 = "Ruhezustand (S4)";
var sleepHibernateStatus$7 = "S4-Ruhezustand";
var sleepInstallHint$7 = "Installiere es über BC250 Control Center → Zusätzliche Einstellungen → Kompatibilität → System.";
var sleepInstant$7 = "Sofort";
var sleepLoading$7 = "Ruhezustand wird geprüft…";
var sleepMode$7 = "MODUS DER STANDBY-TASTE";
var sleepModePause$7 = "Pause";
var sleepModeS3$7 = "S3";
var sleepModeS4$7 = "S4";
var sleepModule$7 = "Modul bc250_pm";
var sleepNotInstalled$7 = "Kein Dienst für den Ruhezustand installiert";
var sleepNow$7 = "Jetzt in Standby";
var sleepOff$7 = "Aus";
var sleepPauseNow$7 = "Schnellpause";
var sleepPowerOff$7 = "VERHALTEN BEIM AUSSCHALTEN";
var sleepReady$7 = "Bereit";
var sleepRefresh$7 = "Status aktualisieren";
var sleepResumeNow$7 = "Pause beenden";
var sleepShutdownDefault$7 = "Normal";
var sleepShutdownDefaultDesc$7 = "Normales Ausschalten (S5) mit deaktiviertem Aufwecken per GPE, um unbeabsichtigtes Einschalten zu verhindern.";
var sleepShutdownWake$7 = "Aufwecken per USB";
var sleepShutdownWakeDesc$7 = "Verwendet S4 mit zram (~5 W). Ein kabelgebundenes Gamepad oder ein 2,4-GHz-Empfänger an einem blauen USB-3.0-Anschluss kann das Board einschalten.";
var sleepStatus$7 = "BEREITSCHAFT BEIM SYSTEMSTART";
var sleepTab$7 = "Ruhezustand";
var sleepThreads$7 = "CPU-Threads";
var sleepTitle$7 = "NATIVER ENERGIESPARMODUS";
var sleepUnlockedWarn$7 = "Bei 8 freigeschalteten Kernen: Nach dem Aufwachen aus S3 sind bis zum Neustart nur 6 verfügbar. S4 oder Schnellpause behalten alle 8.";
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
var ttmAction$7 = "Den Grund unter GPU-Speicherlimit lesen und erneut versuchen, sobald Bootloader oder rpm-ostree frei sind.";
var ttmApply$7 = "Limit anwenden";
var ttmApplyDescription$7 = "Wird als Kernel-Bootargument gespeichert, dasselbe, das die Desktop-App nutzt. Unter Bazzite schreibt rpm-ostree ein neues Deployment, das kann eine Minute dauern.";
var ttmCause$7 = "Dieses System kann das Bootargument nicht behalten, ein anderes Werkzeug hat das Limit bereits gesetzt, oder der Bootloader bzw. rpm-ostree hat die Änderung abgelehnt.";
var ttmFailed$7 = "Das GPU-Speicherlimit konnte nicht geändert werden.";
var ttmGttOverride$7 = "amdgpu.gttsize={value} ist gesetzt und überschreibt dieses Limit; zuerst entfernen.";
var ttmHelp$7 = "Wie viel Systemspeicher die GPU zusätzlich zum VRAM nutzen darf (GTT). Spiele, denen der VRAM ausgeht, weichen dorthin aus.";
var ttmKernelDefault$7 = "Kernel-Standard";
var ttmLegacy$7 = "Eine ältere Control-Center-Version setzt bei jedem Start ein Limit; einmal anwenden oder zurücksetzen, um es ins Bootargument zu übernehmen.";
var ttmLimit$7 = "TTM-Limit";
var ttmNextBoot$7 = "Nächster Start";
var ttmNow$7 = "GTT jetzt";
var ttmReading$7 = "GPU-Speicherlimit wird gelesen…";
var ttmSetElsewhere$7 = "Dieses Limit wurde außerhalb von Control Center gesetzt und bleibt unverändert.";
var ttmSetElsewhereShort$7 = "anderswo gesetzt";
var ttmTitle$7 = "GPU-SPEICHERLIMIT";
var ttmUnavailable$7 = "Auf diesem System lässt sich das GPU-Speicherlimit nicht setzen.";
var ttmVramPending$7 = "Eine neue VRAM-Größe wartet: Beim nächsten Start bleiben {size} Systemspeicher, größere Limits werden daher nicht angeboten.";
var unavailable$7 = "nicht verfügbar";
var unchanged$7 = "Unverändert";
var unknownCause$7 = "Quick Access hat einen Fehler erhalten, der noch nicht mit einer bekannten Komponente übereinstimmt.";
var unlockFrequencies$7 = "Frequenzen freischalten";
var usage$7 = "Auslastung";
var voltageApplyPoints$7 = "Punkte anwenden";
var voltageConfirm$7 = "Der Cyan-Governor startet neu, um die neue Kurve zu lesen; danach wird dein aktueller Frequenzbereich wiederhergestellt. Prüfe die Stabilität, bevor du dich darauf verlässt.";
var voltageCustom$7 = "Eigene";
var voltageDiscard$7 = "Verwerfen";
var voltageGovernor$7 = "Governor";
var voltageHint$7 = "Erhöht die Spannung nur für die Punkte ab 2000 MHz. Darunter lässt sich ein Punkt in 5-mV-Schritten anpassen; der Governor-Wert ist die Untergrenze.";
var voltageLab$7 = "Spannungslabor";
var voltageNeedsCyan$7 = "Starte den Cyan-Governor, um seine Spannungskurve zu ändern.";
var vramAction$7 = "Wählen Sie eine der angebotenen Größen; wiederholt es sich, wenden Sie sie im Desktop-Modus an.";
var vramApply$7 = "VRAM anwenden";
var vramApplyDescription$7 = "Schreibt die VRAM-Zuweisung direkt in den CMOS. Taktfrequenz und Speicher-Timings bleiben unverändert.";
var vramCurrentSize$7 = "Aktuelle Größe";
var vramFailed$7 = "Die VRAM-Größe konnte nicht geändert werden.";
var vramPartition$7 = "VRAM-AUFTEILUNG";
var vramPending$7 = "Änderung ausstehend";
var vramRebootRequired$7 = "Wird erst nach dem nächsten Neustart wirksam.";
var vramTtmConflict$7 = "Das für den nächsten Start gesetzte GPU-Speicherlimit ({limit}) ist größer als die {size} Systemspeicher, die diese VRAM-Größe übrig lässt. Danach das Limit senken.";
var vramUnavailable$7 = "VRAM-Aufteilung ist auf diesem System nicht verfügbar.";
var vrmUnavailable$7 = "Nicht erkannt · siehe Anleitung für den Stromsensor.";
var waitingForSample$7 = "Warte auf Messwert";
var yes$7 = "Ja";
var de = {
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
	backendFailed: backendFailed$7,
	board: board$7,
	boardSetup: boardSetup$7,
	bootAfterRestart: bootAfterRestart$7,
	bootCh7218Fix: bootCh7218Fix$7,
	bootCh7218Vrr: bootCh7218Vrr$7,
	bootCuWarning: bootCuWarning$7,
	bootDisableHdmi21: bootDisableHdmi21$7,
	bootDisableMitigations: bootDisableMitigations$7,
	bootDisableRelink: bootDisableRelink$7,
	bootDisableSmt: bootDisableSmt$7,
	bootDistro: bootDistro$7,
	bootDynamicUma: bootDynamicUma$7,
	bootDynamicUmaOptout: bootDynamicUmaOptout$7,
	bootExternal: bootExternal$7,
	bootForceDsc: bootForceDsc$7,
	bootGddr6: bootGddr6$7,
	bootGddr6Warning: bootGddr6Warning$7,
	bootHdr10: bootHdr10$7,
	bootHdrFormat: bootHdrFormat$7,
	bootIntelIommu: bootIntelIommu$7,
	bootIntelIommuWarning: bootIntelIommuWarning$7,
	bootInvalidValue: bootInvalidValue$7,
	bootIommu: bootIommu$7,
	bootIommuWarning: bootIommuWarning$7,
	bootIsUnsupported: bootIsUnsupported$7,
	bootKexec: bootKexec$7,
	bootKexecWarning: bootKexecWarning$7,
	bootLoader: bootLoader$7,
	bootLoading: bootLoading$7,
	bootLockdown: bootLockdown$7,
	bootLockdownWarning: bootLockdownWarning$7,
	bootLsm: bootLsm$7,
	bootLsmWarning: bootLsmWarning$7,
	bootMastag: bootMastag$7,
	bootMitigationsWarning: bootMitigationsWarning$7,
	bootMuteMessages: bootMuteMessages$7,
	bootNonHws: bootNonHws$7,
	bootNvmePollQueues: bootNvmePollQueues$7,
	bootParameters: bootParameters$7,
	bootPendingRestart: bootPendingRestart$7,
	bootRecheck: bootRecheck$7,
	bootRelink: bootRelink$7,
	bootRestoreDefault: bootRestoreDefault$7,
	bootSmtLive: bootSmtLive$7,
	bootSmtLiveNote: bootSmtLiveNote$7,
	bootSmuGuard: bootSmuGuard$7,
	bootUnlockCu: bootUnlockCu$7,
	bootUnsupported: bootUnsupported$7,
	bootWgpFormat: bootWgpFormat$7,
	bootWgpMask: bootWgpMask$7,
	busyAction: busyAction$7,
	busyCause: busyCause$7,
	busyFailed: busyFailed$7,
	cancel: cancel$7,
	channel: channel$7,
	close: close$7,
	communityAppliedAll: communityAppliedAll$7,
	communityAppliedLaunch: communityAppliedLaunch$7,
	communityAppliedProton: communityAppliedProton$7,
	communityAppliedRadv: communityAppliedRadv$7,
	communityApplyAll: communityApplyAll$7,
	communityApplyLaunch: communityApplyLaunch$7,
	communityApplyProton: communityApplyProton$7,
	communityBackToList: communityBackToList$7,
	communityFrameGen: communityFrameGen$7,
	communityFrameGenOn: communityFrameGenOn$7,
	communityMastagHint: communityMastagHint$7,
	communityMastagTitle: communityMastagTitle$7,
	communityModeAll: communityModeAll$7,
	communityModeAuto: communityModeAuto$7,
	communityModeMatching: communityModeMatching$7,
	communityModeOff: communityModeOff$7,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled$7,
	communityOverlayChoice: communityOverlayChoice$7,
	communityPresets: communityPresets$7,
	communityPresetsEmpty: communityPresetsEmpty$7,
	communityPresetsNotLoaded: communityPresetsNotLoaded$7,
	communityPresetsPartial: communityPresetsPartial$7,
	communityPresetsRefresh: communityPresetsRefresh$7,
	communityPresetsRefreshing: communityPresetsRefreshing$7,
	communityPresetsUpdated: communityPresetsUpdated$7,
	communityRestore: communityRestore$7,
	communityRestored: communityRestored$7,
	communitySelectInstalled: communitySelectInstalled$7,
	communitySteamApiUnavailable: communitySteamApiUnavailable$7,
	communityUpscaler: communityUpscaler$7,
	compatApply: compatApply$7,
	compatConfirm: compatConfirm$7,
	compatFixFrequency: compatFixFrequency$7,
	compatFixMetrics: compatFixMetrics$7,
	compatHint: compatHint$7,
	compatNeedsCyan: compatNeedsCyan$7,
	compatProcessWarning: compatProcessWarning$7,
	compatSetMethod: compatSetMethod$7,
	compatStaged: compatStaged$7,
	compatTemperature: compatTemperature$7,
	compatTitle: compatTitle$7,
	compatUsage: compatUsage$7,
	compute: compute$7,
	contextAction: contextAction$7,
	contextFailed: contextFailed$7,
	controller: controller$7,
	copied: copied$7,
	copyDetails: copyDetails$7,
	copyFailed: copyFailed$7,
	couchApply: couchApply$7,
	couchMemoryTitle: couchMemoryTitle$7,
	couchRestore: couchRestore$7,
	cpuApplyAuto: cpuApplyAuto$7,
	cpuApplyManual: cpuApplyManual$7,
	cpuApplying: cpuApplying$7,
	cpuCause: cpuCause$7,
	cpuCoreLabel: cpuCoreLabel$7,
	cpuCoreLocked: cpuCoreLocked$7,
	cpuCoresSummary: cpuCoresSummary$7,
	cpuDetectHelp: cpuDetectHelp$7,
	cpuDetected: cpuDetected$7,
	cpuEstimatedVid: cpuEstimatedVid$7,
	cpuFrequency: cpuFrequency$7,
	cpuGuidance: cpuGuidance$7,
	cpuHelperUnavailable: cpuHelperUnavailable$7,
	cpuLiveClock: cpuLiveClock$7,
	cpuManual: cpuManual$7,
	cpuManualHelp: cpuManualHelp$7,
	cpuModeBoot: cpuModeBoot$7,
	cpuMonitorApplying: cpuMonitorApplying$7,
	cpuNeedsDetection: cpuNeedsDetection$7,
	cpuNow: cpuNow$7,
	cpuOcTitle: cpuOcTitle$7,
	cpuOnBoot: cpuOnBoot$7,
	cpuOperationFailed: cpuOperationFailed$7,
	cpuPleaseWait: cpuPleaseWait$7,
	cpuPresetBoardAverage: cpuPresetBoardAverage$7,
	cpuPresetMidPoint: cpuPresetMidPoint$7,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$7,
	cpuScale: cpuScale$7,
	cpuServiceAction: cpuServiceAction$7,
	cpuServiceFailed: cpuServiceFailed$7,
	cpuStatusUnavailable: cpuStatusUnavailable$7,
	cpuTarget: cpuTarget$7,
	cpuTemperature: cpuTemperature$7,
	cpuThermalLimit: cpuThermalLimit$7,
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
	cuKernelAction: cuKernelAction$7,
	cuKernelFailed: cuKernelFailed$7,
	cuKernelManaged: cuKernelManaged$7,
	cuOperationFailed: cuOperationFailed$7,
	current: current$7,
	desktopCode: desktopCode$7,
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
	exitStatus: exitStatus$7,
	external: external$7,
	fan: fan$7,
	fanBalanced: fanBalanced$7,
	fanBoost: fanBoost$7,
	fanCause: fanCause$7,
	fanCurvePoints: fanCurvePoints$7,
	fanDeckyOverride: fanDeckyOverride$7,
	fanDesktopControl: fanDesktopControl$7,
	fanDesktopOverride: fanDesktopOverride$7,
	fanDesktopPresets: fanDesktopPresets$7,
	fanExternalAction: fanExternalAction$7,
	fanExternalFailed: fanExternalFailed$7,
	fanGuidance: fanGuidance$7,
	fanHottest: fanHottest$7,
	fanLivePresets: fanLivePresets$7,
	fanManualControl: fanManualControl$7,
	fanManualShort: fanManualShort$7,
	fanModeCurve: fanModeCurve$7,
	fanModeFirmware: fanModeFirmware$7,
	fanModeFixed: fanModeFixed$7,
	fanModeMix: fanModeMix$7,
	fanOperationFailed: fanOperationFailed$7,
	fanOverview: fanOverview$7,
	fanPresets: fanPresets$7,
	fanPresetsHint: fanPresetsHint$7,
	fanPump: fanPump$7,
	fanPumpFloor: fanPumpFloor$7,
	fanPwmChannel: fanPwmChannel$7,
	fanQuiet: fanQuiet$7,
	fanResume: fanResume$7,
	fanRpmObserved: fanRpmObserved$7,
	fanServiceDrives: fanServiceDrives$7,
	fanSharedFloor: fanSharedFloor$7,
	fanStopped: fanStopped$7,
	fanUnverified: fanUnverified$7,
	fanWiring: fanWiring$7,
	fans: fans$7,
	gameCommunity: gameCommunity$7,
	gameCpuNote: gameCpuNote$7,
	gameCurrent: gameCurrent$7,
	gameNoProfile: gameNoProfile$7,
	gameNotRunning: gameNotRunning$7,
	gameProfileActive: gameProfileActive$7,
	gameProfileApplied: gameProfileApplied$7,
	gameProfileNotApplied: gameProfileNotApplied$7,
	gameProfileRestored: gameProfileRestored$7,
	gameProfileSave: gameProfileSave$7,
	gameProfilesAction: gameProfilesAction$7,
	gameProfilesFailed: gameProfilesFailed$7,
	gameSavedShort: gameSavedShort$7,
	gamesEmpty: gamesEmpty$7,
	gddr6Action: gddr6Action$7,
	gddr6Failed: gddr6Failed$7,
	gddr6LiveButton: gddr6LiveButton$7,
	gddr6LiveLeft: gddr6LiveLeft$7,
	gddr6Monitoring: gddr6Monitoring$7,
	gddr6MonitoringHint: gddr6MonitoringHint$7,
	gddr6Off: gddr6Off$7,
	gddr6PatchButton: gddr6PatchButton$7,
	gddr6PatchConfirm: gddr6PatchConfirm$7,
	gddr6PatchInactive: gddr6PatchInactive$7,
	gddr6PatchOk: gddr6PatchOk$7,
	gddr6PatchTitle: gddr6PatchTitle$7,
	gddr6Patching: gddr6Patching$7,
	gddr6Unavailable: gddr6Unavailable$7,
	governor: governor$7,
	governorConflict: governorConflict$7,
	governorMissing: governorMissing$7,
	governorService: governorService$7,
	governorStopped: governorStopped$7,
	governorUnresponsive: governorUnresponsive$7,
	gpuAction: gpuAction$7,
	gpuActiveRange: gpuActiveRange$7,
	gpuBusyCause: gpuBusyCause$7,
	gpuBusyFailed: gpuBusyFailed$7,
	gpuBusyGuidance: gpuBusyGuidance$7,
	gpuCause: gpuCause$7,
	gpuConflictFailed: gpuConflictFailed$7,
	gpuDbusAction: gpuDbusAction$7,
	gpuDbusCause: gpuDbusCause$7,
	gpuDbusFailed: gpuDbusFailed$7,
	gpuDetails: gpuDetails$7,
	gpuFabricClock: gpuFabricClock$7,
	gpuLive: gpuLive$7,
	gpuMemoryClock: gpuMemoryClock$7,
	gpuOperationFailed: gpuOperationFailed$7,
	gpuRangeAction: gpuRangeAction$7,
	gpuRangeCause: gpuRangeCause$7,
	gpuRangeFailed: gpuRangeFailed$7,
	gpuResets: gpuResets$7,
	gpuResetsHint: gpuResetsHint$7,
	gpuResetsNone: gpuResetsNone$7,
	gpuServiceAction: gpuServiceAction$7,
	gpuServiceFailed: gpuServiceFailed$7,
	gpuSocClock: gpuSocClock$7,
	gpuValidatedRange: gpuValidatedRange$7,
	gpuVerifyFailed: gpuVerifyFailed$7,
	gpuVoltage: gpuVoltage$7,
	gpuVoltageFailed: gpuVoltageFailed$7,
	hardwareAction: hardwareAction$7,
	hardwareFailed: hardwareFailed$7,
	helperAction: helperAction$7,
	helperCause: helperCause$7,
	helperFailed: helperFailed$7,
	hide: hide$7,
	highFrequencyCyanOnly: highFrequencyCyanOnly$7,
	highFrequencyPoints: highFrequencyPoints$7,
	highFrequencyPointsHint: highFrequencyPointsHint$7,
	inputVoltage: inputVoltage$7,
	install: install$7,
	installExactProfile: installExactProfile$7,
	internalAction: internalAction$7,
	internalFailed: internalFailed$7,
	keep: keep$7,
	language: language$7,
	launchCoach: launchCoach$7,
	launchCoachHint: launchCoachHint$7,
	launchCoachNeedsProton: launchCoachNeedsProton$7,
	launchCoachNext: launchCoachNext$7,
	layoutGrid: layoutGrid$7,
	layoutList: layoutList$7,
	likelyCause: likelyCause$7,
	liveRoutingUnchanged: liveRoutingUnchanged$7,
	loadingCpu: loadingCpu$7,
	loadingGpu: loadingGpu$7,
	loadingTopology: loadingTopology$7,
	manualApplyWarning: manualApplyWarning$7,
	memory: memory$7,
	memoryAllocation: memoryAllocation$7,
	memoryAndVideo: memoryAndVideo$7,
	memoryBackingSwap: memoryBackingSwap$7,
	memoryFree: memoryFree$7,
	memoryMonitoring: memoryMonitoring$7,
	memoryVideo: memoryVideo$7,
	mode: mode$7,
	monitoring: monitoring$7,
	more: more$7,
	next: next$7,
	no: no$7,
	noResponseAction: noResponseAction$7,
	noResponseFailed: noResponseFailed$7,
	oberonBusy: oberonBusy$7,
	oberonIdle: oberonIdle$7,
	oberonReady: oberonReady$7,
	operationInProgress: operationInProgress$7,
	panelAppearance: panelAppearance$7,
	panelBack: panelBack$7,
	panelDefaultMonitor: panelDefaultMonitor$7,
	panelEntryView: panelEntryView$7,
	panelHome: panelHome$7,
	panelLastView: panelLastView$7,
	panelMemoryTimeout: panelMemoryTimeout$7,
	panelMinutesLeft: panelMinutesLeft$7,
	panelQuick: panelQuick$7,
	panelResetAppearance: panelResetAppearance$7,
	panelSelected: panelSelected$7,
	panelSensorGroup: panelSensorGroup$7,
	pending: pending$7,
	perGameProfiles: perGameProfiles$7,
	persistent: persistent$7,
	personalization: personalization$7,
	power: power$7,
	privilegeAction: privilegeAction$7,
	privilegeFailed: privilegeFailed$7,
	profileBalanced: profileBalanced$7,
	profileBenchmark: profileBenchmark$7,
	profileGaming: profileGaming$7,
	profileRecovery: profileRecovery$7,
	protocolAction: protocolAction$7,
	protocolCause: protocolCause$7,
	protocolFailed: protocolFailed$7,
	pythonAction: pythonAction$7,
	ramTotal: ramTotal$7,
	ramUsed: ramUsed$7,
	readOnly: readOnly$7,
	refreshInterval: refreshInterval$7,
	refreshIntervalHint: refreshIntervalHint$7,
	remove: remove$7,
	removeGame: removeGame$7,
	reportRecorded: reportRecorded$7,
	reportTarget: reportTarget$7,
	reportsClear: reportsClear$7,
	reportsEmpty: reportsEmpty$7,
	reportsSend: reportsSend$7,
	reportsSendAll: reportsSendAll$7,
	reportsSent: reportsSent$7,
	reportsTab: reportsTab$7,
	requestAction: requestAction$7,
	requestFailed: requestFailed$7,
	restartService: restartService$7,
	restore: restore$7,
	retryGuidance: retryGuidance$7,
	runAutomaticFirst: runAutomaticFirst$7,
	safeCuMinimum: safeCuMinimum$7,
	safeRange: safeRange$7,
	save: save$7,
	savedGames: savedGames$7,
	sensorInventory: sensorInventory$7,
	sensorLayout: sensorLayout$7,
	sensorReading: sensorReading$7,
	serviceNotInstalled: serviceNotInstalled$7,
	serviceRemovedBootProfile: serviceRemovedBootProfile$7,
	serviceRunningBoot: serviceRunningBoot$7,
	serviceRunningNoBoot: serviceRunningNoBoot$7,
	serviceStarting: serviceStarting$7,
	serviceStopped: serviceStopped$7,
	serviceStoppedBoot: serviceStoppedBoot$7,
	settingsTab: settingsTab$7,
	sleepActions: sleepActions$7,
	sleepDescPause: sleepDescPause$7,
	sleepDescS3: sleepDescS3$7,
	sleepDescS4: sleepDescS4$7,
	sleepDiskDesc: sleepDiskDesc$7,
	sleepDiskPlatform: sleepDiskPlatform$7,
	sleepDiskShutdown: sleepDiskShutdown$7,
	sleepDiskStorage: sleepDiskStorage$7,
	sleepEightCores: sleepEightCores$7,
	sleepHibernateDisk: sleepHibernateDisk$7,
	sleepHibernateNow: sleepHibernateNow$7,
	sleepHibernateStatus: sleepHibernateStatus$7,
	sleepInstallHint: sleepInstallHint$7,
	sleepInstant: sleepInstant$7,
	sleepLoading: sleepLoading$7,
	sleepMode: sleepMode$7,
	sleepModePause: sleepModePause$7,
	sleepModeS3: sleepModeS3$7,
	sleepModeS4: sleepModeS4$7,
	sleepModule: sleepModule$7,
	sleepNotInstalled: sleepNotInstalled$7,
	sleepNow: sleepNow$7,
	sleepOff: sleepOff$7,
	sleepPauseNow: sleepPauseNow$7,
	sleepPowerOff: sleepPowerOff$7,
	sleepReady: sleepReady$7,
	sleepRefresh: sleepRefresh$7,
	sleepResumeNow: sleepResumeNow$7,
	sleepShutdownDefault: sleepShutdownDefault$7,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$7,
	sleepShutdownWake: sleepShutdownWake$7,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$7,
	sleepStatus: sleepStatus$7,
	sleepTab: sleepTab$7,
	sleepThreads: sleepThreads$7,
	sleepTitle: sleepTitle$7,
	sleepUnlockedWarn: sleepUnlockedWarn$7,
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
	ttmAction: ttmAction$7,
	ttmApply: ttmApply$7,
	ttmApplyDescription: ttmApplyDescription$7,
	ttmCause: ttmCause$7,
	ttmFailed: ttmFailed$7,
	ttmGttOverride: ttmGttOverride$7,
	ttmHelp: ttmHelp$7,
	ttmKernelDefault: ttmKernelDefault$7,
	ttmLegacy: ttmLegacy$7,
	ttmLimit: ttmLimit$7,
	ttmNextBoot: ttmNextBoot$7,
	ttmNow: ttmNow$7,
	ttmReading: ttmReading$7,
	ttmSetElsewhere: ttmSetElsewhere$7,
	ttmSetElsewhereShort: ttmSetElsewhereShort$7,
	ttmTitle: ttmTitle$7,
	ttmUnavailable: ttmUnavailable$7,
	ttmVramPending: ttmVramPending$7,
	unavailable: unavailable$7,
	unchanged: unchanged$7,
	unknownCause: unknownCause$7,
	unlockFrequencies: unlockFrequencies$7,
	usage: usage$7,
	voltageApplyPoints: voltageApplyPoints$7,
	voltageConfirm: voltageConfirm$7,
	voltageCustom: voltageCustom$7,
	voltageDiscard: voltageDiscard$7,
	voltageGovernor: voltageGovernor$7,
	voltageHint: voltageHint$7,
	voltageLab: voltageLab$7,
	voltageNeedsCyan: voltageNeedsCyan$7,
	vramAction: vramAction$7,
	vramApply: vramApply$7,
	vramApplyDescription: vramApplyDescription$7,
	vramCurrentSize: vramCurrentSize$7,
	vramFailed: vramFailed$7,
	vramPartition: vramPartition$7,
	vramPending: vramPending$7,
	vramRebootRequired: vramRebootRequired$7,
	vramTtmConflict: vramTtmConflict$7,
	vramUnavailable: vramUnavailable$7,
	vrmUnavailable: vrmUnavailable$7,
	waitingForSample: waitingForSample$7,
	yes: yes$7
};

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
var backendFailed$6 = "The plugin backend hit an unexpected error.";
var board$6 = "Board";
var boardSetup$6 = "Board setup";
var bootAfterRestart$6 = "Applies after restart.";
var bootCh7218Fix$6 = "CH7218 black-screen fix";
var bootCh7218Vrr$6 = "Force VRR on CH7218";
var bootCuWarning$6 = "Disable the CU Live Manager service before enabling this option. Only use it if your board is stable with 40 compute units.";
var bootDisableHdmi21$6 = "Disable HDMI 2.1 and DSC";
var bootDisableMitigations$6 = "Disable CPU security mitigations";
var bootDisableRelink$6 = "Disable picture recovery";
var bootDisableSmt$6 = "Disable SMT";
var bootDistro$6 = "Distribution";
var bootDynamicUma$6 = "Dynamic UMA";
var bootDynamicUmaOptout$6 = "Disable 512 MiB Dynamic UMA patch";
var bootExternal$6 = "Set outside Control Center";
var bootForceDsc$6 = "Force DSC on VMM7100";
var bootGddr6$6 = "Load the GDDR6 sensor at boot";
var bootGddr6Warning$6 = "The GDDR6 sensor shares the SMU mailbox with Cyan when Cyan uses SMU mode.";
var bootHdr10$6 = "Fixed HDR10+ payload (experimental)";
var bootHdrFormat$6 = "54 hexadecimal digits starting with 8b8490.";
var bootIntelIommu$6 = "Intel IOMMU flag (Anti-cheat / EAC)";
var bootIntelIommuWarning$6 = "Sets intel_iommu=on on the kernel command line. AMD hardware ignores this flag, but Easy Anti-Cheat (such as Fortnite) requires it to be present at boot. The change applies after reboot and can be restored from Control Center.";
var bootInvalidValue$6 = "Check the parameter format.";
var bootIommu$6 = "Strict IOMMU mode (Anti-cheat / EAC)";
var bootIommuWarning$6 = "Sets iommu.passthrough=0 on the kernel command line, required by Easy Anti-Cheat (such as Fortnite) on Linux. Make sure Ciphay's IOMMU GPU fix is installed so the BC-250 GPU stays in identity mode. The change applies after reboot and can be restored from Control Center.";
var bootIsUnsupported$6 = "Unavailable on the running kernel";
var bootKexec$6 = "Disable kexec at boot (Anti-cheat / EAC)";
var bootKexecWarning$6 = "Sets sysctl.kernel.kexec_load_disabled=1 on the kernel command line so the running kernel cannot be replaced via kexec. Required by Easy Anti-Cheat (such as Fortnite) on Linux. The change applies after reboot and can be restored from Control Center.";
var bootLoader$6 = "Boot loader";
var bootLoading$6 = "Checking boot options…";
var bootLockdown$6 = "Kernel lockdown · integrity (Anti-cheat / EAC)";
var bootLockdownWarning$6 = "Sets lockdown=integrity on the kernel command line to block unsigned kernel modifications, required by Easy Anti-Cheat (such as Fortnite) on Linux. Note: while active, direct flashrom writes are blocked until you disable it. The change applies after reboot and can be restored from Control Center.";
var bootLsm$6 = "BPF LSM stack (Ubuntu 26.04 or older · EAC)";
var bootLsmWarning$6 = "Sets lsm=landlock,lockdown,yama,integrity,apparmor,bpf on the kernel command line. Easy Anti-Cheat Linux v2 requires this on Ubuntu 26.04 or older alongside lockdown=integrity, iommu.passthrough=0 and sysctl.kernel.kexec_load_disabled=1. The change applies after reboot and can be restored from Control Center.";
var bootMastag$6 = "MastaG kernel options";
var bootMitigationsWarning$6 = "Disabling CPU mitigations reduces protection against processor vulnerabilities.";
var bootMuteMessages$6 = "Hide boot messages";
var bootNonHws$6 = "Use the non-HWS GPU scheduler";
var bootNvmePollQueues$6 = "NVMe polling queues (S3 sleep)";
var bootParameters$6 = "Boot parameters";
var bootPendingRestart$6 = "Pending restart";
var bootRecheck$6 = "Refresh boot options";
var bootRelink$6 = "Recover picture at boot";
var bootRestoreDefault$6 = "Restore default";
var bootSmtLive$6 = "SMT right now (current session)";
var bootSmtLiveNote$6 = "Toggles simultaneous multithreading immediately without rebooting; resets on next boot.";
var bootSmuGuard$6 = "Protect the SMU at boot";
var bootUnlockCu$6 = "Unlock 40 compute units";
var bootUnsupported$6 = "This boot configuration is not supported here. Check boot options in Desktop Mode.";
var bootWgpFormat$6 = "Four hexadecimal masks, e.g. 0x1,0x1,0x1,0x1.";
var bootWgpMask$6 = "Selective CU mask";
var busyAction$6 = "Wait for the current operation to finish, refresh, and retry once.";
var busyCause$6 = "A previous press, Desktop workflow, or external toolkit still holds the hardware lock.";
var busyFailed$6 = "Another BC250 operation is still running.";
var cancel$6 = "Cancel";
var channel$6 = "PWM channel";
var close$6 = "Dismiss";
var communityAppliedAll$6 = "Applied community configuration for {game}.";
var communityAppliedLaunch$6 = "Steam launch options updated for this game.";
var communityAppliedProton$6 = "Proton tool set to {tool}.";
var communityAppliedRadv$6 = "RADV ~/.drirc override active";
var communityApplyAll$6 = "Apply fix";
var communityApplyLaunch$6 = "Apply launch";
var communityApplyProton$6 = "Set Proton";
var communityBackToList$6 = "All games";
var communityFrameGen$6 = "Frame Gen";
var communityFrameGenOn$6 = "On";
var communityMastagHint$6 = "MastaG Proton applies matching settings automatically at launch.";
var communityMastagTitle$6 = "MastaG Proton preset";
var communityModeAll$6 = "All";
var communityModeAuto$6 = "Auto";
var communityModeMatching$6 = "Match";
var communityModeOff$6 = "Off";
var communityNoCompatibleInstalled$6 = "No installed Steam games match the catalogs yet.";
var communityOverlayChoice$6 = "Keep overlay selection";
var communityPresets$6 = "Community presets";
var communityPresetsEmpty$6 = "No community preset found for this game.";
var communityPresetsNotLoaded$6 = "Catalogs not downloaded yet. Refresh to check MastaG & community fixes.";
var communityPresetsPartial$6 = "Partial refresh failed: {sources}. Keeping cached data.";
var communityPresetsRefresh$6 = "Refresh catalogs";
var communityPresetsRefreshing$6 = "Refreshing…";
var communityPresetsUpdated$6 = "Catalogs updated.";
var communityRestore$6 = "Reset fix";
var communityRestored$6 = "Community overrides cleared for this game.";
var communitySelectInstalled$6 = "Compatible installed games";
var communitySteamApiUnavailable$6 = "Steam client API unavailable here. RADV rule saved; apply Steam options in Desktop Mode.";
var communityUpscaler$6 = "Upscaler";
var compatApply$6 = "Apply compatibility";
var compatConfirm$6 = "Cyan restarts to apply this. If it was answering, your current frequency range is put back.";
var compatFixFrequency$6 = "Fix frequencies";
var compatFixMetrics$6 = "Fix metrics";
var compatHint$6 = "Only touch this if the readings above look wrong.";
var compatNeedsCyan$6 = "Install Cyan (or stop Oberon) from Desktop Mode to change this.";
var compatProcessWarning$6 = "The process reading goes through every open file of every program. With a game open, Cyan stops answering: the range, the +2000 MHz points and the voltage lab stop working until the game closes. busy-flag is the default.";
var compatSetMethod$6 = "Governor method";
var compatStaged$6 = "Cyan is not running: the change is saved and Cyan is restarted with it (if it is enabled) or uses it on its next start.";
var compatTemperature$6 = "Temperature reading";
var compatTitle$6 = "Compatibility";
var compatUsage$6 = "Usage reading";
var compute$6 = "COMPUTE UNITS";
var contextAction$6 = "Use BC250 Control Center in Desktop Mode on this system.";
var contextFailed$6 = "This system cannot run Quick Access.";
var controller$6 = "Controller";
var copied$6 = "Details copied";
var copyDetails$6 = "Copy details";
var copyFailed$6 = "Copying is not available here";
var couchApply$6 = "Apply profile";
var couchMemoryTitle$6 = "Couch 250 memory profiles";
var couchRestore$6 = "Restore previous settings";
var cpuApplyAuto$6 = "Apply OC · automatic scale";
var cpuApplyManual$6 = "Apply OC · manual scale";
var cpuApplying$6 = "Applying CPU overclock";
var cpuCause$6 = "The detector, stress dependency, SMU helper, or selected profile did not complete safely.";
var cpuCoreLabel$6 = "Core";
var cpuCoreLocked$6 = "Locked";
var cpuCoresSummary$6 = "{active}/{total} cores · {threads} threads";
var cpuDetectHelp$6 = "Calibrates under load and applies the exact result";
var cpuDetected$6 = "Detected configuration";
var cpuEstimatedVid$6 = "Estimated VID";
var cpuFrequency$6 = "Target frequency";
var cpuGuidance$6 = "Review the validated profile in Desktop Mode.";
var cpuHelperUnavailable$6 = "The protected CPU helper is unavailable.";
var cpuLiveClock$6 = "Live frequency";
var cpuManual$6 = "Manual scale";
var cpuManualHelp$6 = "Requires automatic detection at this frequency";
var cpuModeBoot$6 = "Boot service";
var cpuMonitorApplying$6 = "Please wait: the CPU overclock at {target} MHz is being applied and stress-tested. Watch the temperatures while it runs.";
var cpuNeedsDetection$6 = "Run temporary detection before applying or saving a profile.";
var cpuNow$6 = "Current clock";
var cpuOcTitle$6 = "Overclock";
var cpuOnBoot$6 = "Applied at boot";
var cpuOperationFailed$6 = "The CPU operation failed.";
var cpuPleaseWait$6 = "Please wait · the test is running";
var cpuPresetBoardAverage$6 = "Average board";
var cpuPresetMidPoint$6 = "Mid point";
var cpuPresetSafeMaximum$6 = "Safe maximum";
var cpuScale$6 = "SMU scale";
var cpuServiceAction$6 = "Install it only after the exact profile passed its live test in this boot.";
var cpuServiceFailed$6 = "The CPU boot service did not change.";
var cpuStatusUnavailable$6 = "The protected CPU state could not be read.";
var cpuTarget$6 = "Target";
var cpuTemperature$6 = "Temperature";
var cpuThermalLimit$6 = "Thermal limit";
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
var cuKernelAction$6 = "Turn the kernel CU unlock off in Desktop Mode to change routing here.";
var cuKernelFailed$6 = "The kernel manages the Compute Units.";
var cuKernelManaged$6 = "The BC-250 kernel manages the compute units (bc250_cc_write_mode=3) and unlocked all of them at boot. This tab is read-only; turn the kernel CU unlock off in Desktop Mode to change routing.";
var cuOperationFailed$6 = "The CU operation failed.";
var current$6 = "CURRENT";
var desktopCode$6 = "Desktop code";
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
var exitStatus$6 = "Exit status";
var external$6 = "Topology changed outside Quick Access.";
var fan$6 = "FAN";
var fanBalanced$6 = "Balanced";
var fanBoost$6 = "Boost";
var fanCause$6 = "The NCT driver, hwmon route, PWM channel, or write read-back is unavailable.";
var fanCurvePoints$6 = "Curve · {count} points";
var fanDeckyOverride$6 = "Temporary override from Decky";
var fanDesktopControl$6 = "Following Desktop";
var fanDesktopOverride$6 = "Manual change from Desktop";
var fanDesktopPresets$6 = "Desktop presets";
var fanExternalAction$6 = "Take control back on the Desktop's Fans page first.";
var fanExternalFailed$6 = "The fan is handed to another program.";
var fanGuidance$6 = "Return the channel to Automatic and retry.";
var fanHottest$6 = "Hottest sensor";
var fanLivePresets$6 = "Live presets";
var fanManualControl$6 = "Manual PWM control";
var fanManualShort$6 = "Manual PWM";
var fanModeCurve$6 = "Curve";
var fanModeFirmware$6 = "BIOS";
var fanModeFixed$6 = "Fixed";
var fanModeMix$6 = "Mix";
var fanOperationFailed$6 = "The fan operation failed.";
var fanOverview$6 = "Overview";
var fanPresets$6 = "Presets";
var fanPresetsHint$6 = "Each preset sets the active system fans together, never PWM2 or a header marked as a pump. Speeds start at 20 %.";
var fanPump$6 = "Pump";
var fanPumpFloor$6 = "This header drives a pump: it never runs below 30 %.";
var fanPwmChannel$6 = "Fan headers";
var fanQuiet$6 = "Quiet";
var fanResume$6 = "Resume fan service";
var fanRpmObserved$6 = "RPM observed";
var fanServiceDrives$6 = "The desktop's fan service drives this header. A speed set here pauses it until you resume it.";
var fanSharedFloor$6 = "Decky uses at least 20% for fixed-speed presets.";
var fanStopped$6 = "Fan stopped";
var fanUnverified$6 = "wiring unverified";
var fanWiring$6 = "PWM 2 is the default channel; confirm pump/fan wiring before applying a manual speed.";
var fans$6 = "Fans";
var gameCommunity$6 = "Community";
var gameCpuNote$6 = "The CPU keeps its current tuning: its overclock is only trusted after a stress test, which cannot run every time a game starts.";
var gameCurrent$6 = "Playing";
var gameNoProfile$6 = "No profile: it runs with your current settings";
var gameNotRunning$6 = "Start a game to give it its own GPU profile and fan preset.";
var gameProfileActive$6 = "ACTIVE";
var gameProfileApplied$6 = "Game profile applied";
var gameProfileNotApplied$6 = "Game profile not applied";
var gameProfileRestored$6 = "Your previous settings are back";
var gameProfileSave$6 = "Save for this game";
var gameProfilesAction$6 = "Remove a game you no longer play, then save again.";
var gameProfilesFailed$6 = "The per-game profile was not saved.";
var gameSavedShort$6 = "Saved";
var gamesEmpty$6 = "No games saved yet.";
var gddr6Action$6 = "It needs P3.0 firmware and a GPU governor that has finished starting.";
var gddr6Failed$6 = "The GDDR6 temperature patch was not applied.";
var gddr6LiveButton$6 = "Monitor live";
var gddr6LiveLeft$6 = "Live · {minutes} min left";
var gddr6Monitoring$6 = "GDDR6 monitoring";
var gddr6MonitoringHint$6 = "Reads each memory chip's temperature through the SMU while it is on, for 10 minutes at most; then it turns itself off, as in the desktop app. The SMU is shared with the GPU governor and the CPU overclock.";
var gddr6Off$6 = "Monitoring is off";
var gddr6PatchButton$6 = "Apply the GDDR6 patch (this boot)";
var gddr6PatchConfirm$6 = "Writes the reviewed bc250-memory-temperature patch into the SMU so the memory temperatures can be read, until the next reboot. It is reverse-engineered and, by its own author, not fully verified: a wrong state could disturb GDDR6 traffic and cause instability or a crash. Only for P3.0 firmware; it waits if the GPU governor is starting.";
var gddr6PatchInactive$6 = "The GDDR6 patch is not applied this boot.";
var gddr6PatchOk$6 = "Apply patch";
var gddr6PatchTitle$6 = "Apply the GDDR6 temperature patch?";
var gddr6Patching$6 = "Applying the GDDR6 patch…";
var gddr6Unavailable$6 = "Not detected · apply the SMU patch from Desktop Mode first.";
var governor$6 = "Governor";
var governorConflict$6 = "Cyan and Oberon are both active. Stop one in Desktop Mode.";
var governorMissing$6 = "Enable Cyan or Oberon in Desktop Mode.";
var governorService$6 = "Governor service";
var governorStopped$6 = "The governor service is not running. Use Enable service below.";
var governorUnresponsive$6 = "Cyan is not answering (the \"process\" usage reading blocks it while a game runs). Range controls will fail until it answers; switch Usage reading to busy-flag.";
var gpuAction$6 = "Refresh GPU status and verify the active governor in Desktop Mode.";
var gpuActiveRange$6 = "Active range";
var gpuBusyCause$6 = "The GPU is not at the idle state required for this Oberon change.";
var gpuBusyFailed$6 = "The GPU is not idle.";
var gpuBusyGuidance$6 = "Wait for the GPU to return to 1000 MHz, then retry.";
var gpuCause$6 = "The active governor or live hardware state did not verify the requested change.";
var gpuConflictFailed$6 = "Cyan and Oberon are both active.";
var gpuDbusAction$6 = "In Desktop Mode, keep one governor active and wait for D-Bus to show Connected.";
var gpuDbusCause$6 = "Cyan is stopped, still starting, misconfigured, or conflicting with Oberon.";
var gpuDbusFailed$6 = "The GPU governor controls are not ready.";
var gpuDetails$6 = "Details";
var gpuFabricClock$6 = "Fabric clock";
var gpuLive$6 = "Live GPU";
var gpuMemoryClock$6 = "Memory clock";
var gpuOperationFailed$6 = "The GPU operation failed.";
var gpuRangeAction$6 = "Refresh and choose one of the GPU profiles or safe points currently displayed.";
var gpuRangeCause$6 = "The requested point is outside the safe table reported by the active governor.";
var gpuRangeFailed$6 = "The selected GPU range is not supported now.";
var gpuResets$6 = "GPU resets";
var gpuResetsHint$6 = "The kernel log shows the GPU hung since this boot started. The details are under GPU › Details.";
var gpuResetsNone$6 = "None this boot";
var gpuServiceAction$6 = "In Desktop Mode, keep only one governor enabled and check its service status.";
var gpuServiceFailed$6 = "The GPU governor service did not change.";
var gpuSocClock$6 = "SoC clock";
var gpuValidatedRange$6 = "Validated range";
var gpuVerifyFailed$6 = "The GPU did not confirm the change.";
var gpuVoltage$6 = "Voltage";
var gpuVoltageFailed$6 = "The GPU voltage curve was not changed.";
var hardwareAction$6 = "Restart into the BC250 kernel and check that the GPU (1002:13fe) is listed.";
var hardwareFailed$6 = "BC-250 hardware was not detected.";
var helperAction$6 = "Reinstall BC250 Control Center from Desktop Mode and repair Quick Access.";
var helperCause$6 = "The helper is absent, has incorrect root ownership, or can be modified by another user.";
var helperFailed$6 = "The protected BC250 helper is missing or unsafe.";
var hide$6 = "Hide details";
var highFrequencyCyanOnly$6 = "Available only while the Cyan governor is active.";
var highFrequencyPoints$6 = "TOML safe-points above 2000 MHz";
var highFrequencyPointsHint$6 = "Experimental. Not guaranteed stable and can crash the display or system. This only edits the TOML file; it does not change the live GPU range.";
var inputVoltage$6 = "Input";
var install$6 = "Install service";
var installExactProfile$6 = "Only the exact profile applied and verified during this boot will be installed.";
var internalAction$6 = "Retry once; if it repeats, copy the details for support.";
var internalFailed$6 = "The helper stopped unexpectedly.";
var keep$6 = "Keep target";
var language$6 = "Language";
var launchCoach$6 = "First-launch assistant";
var launchCoachHint$6 = "Offer game settings the first time you launch a compatible game.";
var launchCoachNeedsProton$6 = "Choose an installed MastaG Proton to use these graphics options.";
var launchCoachNext$6 = "Saved settings take effect the next time the game starts.";
var layoutGrid$6 = "Grid";
var layoutList$6 = "List";
var likelyCause$6 = "Likely cause";
var liveRoutingUnchanged$6 = "Live routing will not change.";
var loadingCpu$6 = "Reading CPU helper and telemetry…";
var loadingGpu$6 = "Reading GPU status…";
var loadingTopology$6 = "Reading WGP topology…";
var manualApplyWarning$6 = "Stress-tested like on the desktop: 100 MHz steps up to the detected frequency with this scale held (about 1–2 min). If any step fails, the detected profile is restored. Watch temperature before installing the service.";
var memory$6 = "MEMORY";
var memoryAllocation$6 = "Allocation";
var memoryAndVideo$6 = "Memory & video";
var memoryBackingSwap$6 = "Disk-backed swap";
var memoryFree$6 = "Available";
var memoryMonitoring$6 = "Memory monitoring";
var memoryVideo$6 = "Graphics";
var mode$6 = "Mode";
var monitoring$6 = "Monitoring";
var more$6 = "More frequencies";
var next$6 = "Next step";
var no$6 = "No";
var noResponseAction$6 = "Close and reopen Quick Access; if it repeats, restart Decky Loader.";
var noResponseFailed$6 = "The plugin backend did not answer.";
var oberonBusy$6 = "Wait for the GPU to return to 1000 MHz";
var oberonIdle$6 = "Idle changes only";
var oberonReady$6 = "Ready to change";
var operationInProgress$6 = "A hardware operation is running; GPU/CU status will resume once it finishes.";
var panelAppearance$6 = "Appearance";
var panelBack$6 = "Back";
var panelDefaultMonitor$6 = "Default sensor group";
var panelEntryView$6 = "Open Quick Access on";
var panelHome$6 = "Main menu";
var panelLastView$6 = "Last page";
var panelMemoryTimeout$6 = "GDDR6 session length";
var panelMinutesLeft$6 = "{minutes} min remaining";
var panelQuick$6 = "Quick access";
var panelResetAppearance$6 = "Reset appearance";
var panelSelected$6 = "Selected";
var panelSensorGroup$6 = "Sensor group";
var pending$6 = "pending";
var perGameProfiles$6 = "Per-game profiles";
var persistent$6 = "Persistent";
var personalization$6 = "Personalization";
var power$6 = "POWER";
var privilegeAction$6 = "Restart Decky Loader; if it repeats, reinstall Quick Access from Desktop Mode.";
var privilegeFailed$6 = "Quick Access is not running with root rights.";
var profileBalanced$6 = "Balanced";
var profileBenchmark$6 = "Benchmark";
var profileGaming$6 = "Gaming";
var profileRecovery$6 = "Recovery";
var protocolAction$6 = "Repair Quick Access in Desktop Mode, then restart Decky Loader.";
var protocolCause$6 = "Only part of BC250 Control Center was updated, or Decky kept an older plugin process running.";
var protocolFailed$6 = "Quick Access and its helper are different versions.";
var pythonAction$6 = "The helper needs Python 3.11 or newer; update the system, then reinstall from Desktop Mode.";
var ramTotal$6 = "RAM total";
var ramUsed$6 = "RAM used";
var readOnly$6 = "read only";
var refreshInterval$6 = "Refresh interval";
var refreshIntervalHint$6 = "Controls how often the Monitor tab and GDDR6 sensors refresh. It does not slow down applying a change.";
var remove$6 = "Remove service";
var removeGame$6 = "Remove";
var reportRecorded$6 = "Recorded at";
var reportTarget$6 = "Action / target";
var reportsClear$6 = "Clear";
var reportsEmpty$6 = "No errors recorded.";
var reportsSend$6 = "Send report";
var reportsSendAll$6 = "Send all";
var reportsSent$6 = "Report sent: {id}";
var reportsTab$6 = "Reports";
var requestAction$6 = "Close and reopen Quick Access, then choose one of the values shown.";
var requestFailed$6 = "The panel asked for a value that is not offered.";
var restartService$6 = "Restart service";
var restore$6 = "Restore live state";
var retryGuidance$6 = "Wait a few seconds and retry.";
var runAutomaticFirst$6 = "Run automatic scale first";
var safeCuMinimum$6 = "Quick Access keeps a safe 24 CU minimum.";
var safeRange$6 = "validated range";
var save$6 = "Save selection";
var savedGames$6 = "Saved games";
var sensorInventory$6 = "Kernel sensor inventory";
var sensorLayout$6 = "Sensor layout";
var sensorReading$6 = "Reading sensors…";
var serviceNotInstalled$6 = "No governor service is installed. Prepare one in Desktop Mode.";
var serviceRemovedBootProfile$6 = "The service is removed; the detected profile remains available during this boot.";
var serviceRunningBoot$6 = "Running · starts at boot";
var serviceRunningNoBoot$6 = "Running · not enabled at boot";
var serviceStarting$6 = "Starting or failing to start · retrying";
var serviceStopped$6 = "Stopped · off at boot";
var serviceStoppedBoot$6 = "Stopped · enabled at boot";
var settingsTab$6 = "Settings";
var sleepActions$6 = "QUICK ACTIONS";
var sleepDescPause$6 = "Quick Pause: freezes game (SIGSTOP), mutes audio, sleeps TV & quiets fans (65°C guard). Instant wake, keeps all cores.";
var sleepDescS3$6 = "ACPI S3 (~10 W): <1 s down, ~6–15 s wake. Keeps your game & session alive.";
var sleepDescS4$6 = "Hibernation S4 (~5.5 W): saves RAM to disk and powers off. Preserves all unlocked cores.";
var sleepDiskDesc$6 = "Switch to Shutdown if ACPI Platform leaves fans or LEDs on after hibernating.";
var sleepDiskPlatform$6 = "Platform";
var sleepDiskShutdown$6 = "Shutdown";
var sleepDiskStorage$6 = "To disk";
var sleepEightCores$6 = "8 cores";
var sleepHibernateDisk$6 = "S4 HIBERNATION SHUTDOWN";
var sleepHibernateNow$6 = "Hibernate (S4)";
var sleepHibernateStatus$6 = "S4 hibernation";
var sleepInstallHint$6 = "Install it from BC250 Control Center → Additional Settings → Compatibility → System.";
var sleepInstant$6 = "Instant";
var sleepLoading$6 = "Checking sleep…";
var sleepMode$6 = "SLEEP BUTTON MODE";
var sleepModePause$6 = "Pause";
var sleepModeS3$6 = "S3";
var sleepModeS4$6 = "S4";
var sleepModule$6 = "bc250_pm module";
var sleepNotInstalled$6 = "No sleep provider installed";
var sleepNow$6 = "Sleep Now";
var sleepOff$6 = "Off";
var sleepPauseNow$6 = "Quick Pause";
var sleepPowerOff$6 = "POWER OFF BEHAVIOR";
var sleepReady$6 = "Ready";
var sleepRefresh$6 = "Refresh status";
var sleepResumeNow$6 = "Resume Pause";
var sleepShutdownDefault$6 = "Normal";
var sleepShutdownDefaultDesc$6 = "Standard S5 power off with GPE wake disabled (prevents spontaneous wakeups).";
var sleepShutdownWake$6 = "USB Wake";
var sleepShutdownWakeDesc$6 = "Uses S4-zram path (~5 W) so a wired or 2.4 GHz gamepad in a blue USB 3.0 port powers the board on.";
var sleepStatus$6 = "BOOT READINESS";
var sleepTab$6 = "Sleep";
var sleepThreads$6 = "CPU threads";
var sleepTitle$6 = "NATIVE SLEEP";
var sleepUnlockedWarn$6 = "8-core unlock: S3 wakes with 6 cores until reboot. Use S4 or Quick Pause to keep all 8.";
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
var ttmAction$6 = "Read the reason under GPU memory limit, then retry once the boot loader or rpm-ostree is idle.";
var ttmApply$6 = "Apply limit";
var ttmApplyDescription$6 = "Saved as a kernel boot argument, the same one the desktop app uses. On Bazzite, rpm-ostree writes a new deployment, which can take a minute.";
var ttmCause$6 = "This system cannot keep the boot argument, another tool already set the limit, or the boot loader or rpm-ostree refused the change.";
var ttmFailed$6 = "The GPU memory limit could not be changed.";
var ttmGttOverride$6 = "amdgpu.gttsize={value} is set and overrides this limit; remove it first.";
var ttmHelp$6 = "How much system memory the GPU may use on top of its VRAM (GTT). Games that run out of VRAM spill into it.";
var ttmKernelDefault$6 = "Kernel default";
var ttmLegacy$6 = "An older Control Center release re-applies a limit at every boot; apply or restore once to move it to the boot argument.";
var ttmLimit$6 = "TTM limit";
var ttmNextBoot$6 = "Next boot";
var ttmNow$6 = "GTT now";
var ttmReading$6 = "Reading the GPU memory limit…";
var ttmSetElsewhere$6 = "This limit was set outside Control Center and is left as it is.";
var ttmSetElsewhereShort$6 = "set elsewhere";
var ttmTitle$6 = "GPU MEMORY LIMIT";
var ttmUnavailable$6 = "The GPU memory limit cannot be set on this system.";
var ttmVramPending$6 = "A new VRAM size is waiting: the next boot has {size} of system memory, so larger limits are not offered.";
var unavailable$6 = "unavailable";
var unchanged$6 = "No change";
var unknownCause$6 = "Quick Access received a failure that does not match a known component yet.";
var unlockFrequencies$6 = "Unlock frequencies";
var usage$6 = "Usage";
var voltageApplyPoints$6 = "Apply points";
var voltageConfirm$6 = "The Cyan governor restarts to read the new curve, then your current frequency range is restored. Test stability before relying on it.";
var voltageCustom$6 = "Custom";
var voltageDiscard$6 = "Discard";
var voltageGovernor$6 = "Governor";
var voltageHint$6 = "Adds voltage only to the points from 2000 MHz up. Below, adjust one point in 5 mV steps; the governor value is the floor.";
var voltageLab$6 = "Voltage laboratory";
var voltageNeedsCyan$6 = "Start the Cyan governor to change its voltage curve.";
var vramAction$6 = "Choose one of the offered sizes; if it repeats, apply it from Desktop Mode.";
var vramApply$6 = "Apply VRAM";
var vramApplyDescription$6 = "Writes the VRAM allocation directly to CMOS. Clock speed and memory timings are left untouched.";
var vramCurrentSize$6 = "Current size";
var vramFailed$6 = "The VRAM size could not be changed.";
var vramPartition$6 = "VRAM PARTITION";
var vramPending$6 = "Change pending";
var vramRebootRequired$6 = "Takes effect after your next reboot.";
var vramTtmConflict$6 = "The GPU memory limit set for the next boot ({limit}) is larger than the {size} of system memory this VRAM size leaves. Lower the limit afterwards.";
var vramUnavailable$6 = "VRAM partitioning is unavailable on this system.";
var vrmUnavailable$6 = "Not detected · check the power sensor guide.";
var waitingForSample$6 = "Waiting for sample";
var yes$6 = "Yes";
var en = {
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
	backendFailed: backendFailed$6,
	board: board$6,
	boardSetup: boardSetup$6,
	bootAfterRestart: bootAfterRestart$6,
	bootCh7218Fix: bootCh7218Fix$6,
	bootCh7218Vrr: bootCh7218Vrr$6,
	bootCuWarning: bootCuWarning$6,
	bootDisableHdmi21: bootDisableHdmi21$6,
	bootDisableMitigations: bootDisableMitigations$6,
	bootDisableRelink: bootDisableRelink$6,
	bootDisableSmt: bootDisableSmt$6,
	bootDistro: bootDistro$6,
	bootDynamicUma: bootDynamicUma$6,
	bootDynamicUmaOptout: bootDynamicUmaOptout$6,
	bootExternal: bootExternal$6,
	bootForceDsc: bootForceDsc$6,
	bootGddr6: bootGddr6$6,
	bootGddr6Warning: bootGddr6Warning$6,
	bootHdr10: bootHdr10$6,
	bootHdrFormat: bootHdrFormat$6,
	bootIntelIommu: bootIntelIommu$6,
	bootIntelIommuWarning: bootIntelIommuWarning$6,
	bootInvalidValue: bootInvalidValue$6,
	bootIommu: bootIommu$6,
	bootIommuWarning: bootIommuWarning$6,
	bootIsUnsupported: bootIsUnsupported$6,
	bootKexec: bootKexec$6,
	bootKexecWarning: bootKexecWarning$6,
	bootLoader: bootLoader$6,
	bootLoading: bootLoading$6,
	bootLockdown: bootLockdown$6,
	bootLockdownWarning: bootLockdownWarning$6,
	bootLsm: bootLsm$6,
	bootLsmWarning: bootLsmWarning$6,
	bootMastag: bootMastag$6,
	bootMitigationsWarning: bootMitigationsWarning$6,
	bootMuteMessages: bootMuteMessages$6,
	bootNonHws: bootNonHws$6,
	bootNvmePollQueues: bootNvmePollQueues$6,
	bootParameters: bootParameters$6,
	bootPendingRestart: bootPendingRestart$6,
	bootRecheck: bootRecheck$6,
	bootRelink: bootRelink$6,
	bootRestoreDefault: bootRestoreDefault$6,
	bootSmtLive: bootSmtLive$6,
	bootSmtLiveNote: bootSmtLiveNote$6,
	bootSmuGuard: bootSmuGuard$6,
	bootUnlockCu: bootUnlockCu$6,
	bootUnsupported: bootUnsupported$6,
	bootWgpFormat: bootWgpFormat$6,
	bootWgpMask: bootWgpMask$6,
	busyAction: busyAction$6,
	busyCause: busyCause$6,
	busyFailed: busyFailed$6,
	cancel: cancel$6,
	channel: channel$6,
	close: close$6,
	communityAppliedAll: communityAppliedAll$6,
	communityAppliedLaunch: communityAppliedLaunch$6,
	communityAppliedProton: communityAppliedProton$6,
	communityAppliedRadv: communityAppliedRadv$6,
	communityApplyAll: communityApplyAll$6,
	communityApplyLaunch: communityApplyLaunch$6,
	communityApplyProton: communityApplyProton$6,
	communityBackToList: communityBackToList$6,
	communityFrameGen: communityFrameGen$6,
	communityFrameGenOn: communityFrameGenOn$6,
	communityMastagHint: communityMastagHint$6,
	communityMastagTitle: communityMastagTitle$6,
	communityModeAll: communityModeAll$6,
	communityModeAuto: communityModeAuto$6,
	communityModeMatching: communityModeMatching$6,
	communityModeOff: communityModeOff$6,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled$6,
	communityOverlayChoice: communityOverlayChoice$6,
	communityPresets: communityPresets$6,
	communityPresetsEmpty: communityPresetsEmpty$6,
	communityPresetsNotLoaded: communityPresetsNotLoaded$6,
	communityPresetsPartial: communityPresetsPartial$6,
	communityPresetsRefresh: communityPresetsRefresh$6,
	communityPresetsRefreshing: communityPresetsRefreshing$6,
	communityPresetsUpdated: communityPresetsUpdated$6,
	communityRestore: communityRestore$6,
	communityRestored: communityRestored$6,
	communitySelectInstalled: communitySelectInstalled$6,
	communitySteamApiUnavailable: communitySteamApiUnavailable$6,
	communityUpscaler: communityUpscaler$6,
	compatApply: compatApply$6,
	compatConfirm: compatConfirm$6,
	compatFixFrequency: compatFixFrequency$6,
	compatFixMetrics: compatFixMetrics$6,
	compatHint: compatHint$6,
	compatNeedsCyan: compatNeedsCyan$6,
	compatProcessWarning: compatProcessWarning$6,
	compatSetMethod: compatSetMethod$6,
	compatStaged: compatStaged$6,
	compatTemperature: compatTemperature$6,
	compatTitle: compatTitle$6,
	compatUsage: compatUsage$6,
	compute: compute$6,
	contextAction: contextAction$6,
	contextFailed: contextFailed$6,
	controller: controller$6,
	copied: copied$6,
	copyDetails: copyDetails$6,
	copyFailed: copyFailed$6,
	couchApply: couchApply$6,
	couchMemoryTitle: couchMemoryTitle$6,
	couchRestore: couchRestore$6,
	cpuApplyAuto: cpuApplyAuto$6,
	cpuApplyManual: cpuApplyManual$6,
	cpuApplying: cpuApplying$6,
	cpuCause: cpuCause$6,
	cpuCoreLabel: cpuCoreLabel$6,
	cpuCoreLocked: cpuCoreLocked$6,
	cpuCoresSummary: cpuCoresSummary$6,
	cpuDetectHelp: cpuDetectHelp$6,
	cpuDetected: cpuDetected$6,
	cpuEstimatedVid: cpuEstimatedVid$6,
	cpuFrequency: cpuFrequency$6,
	cpuGuidance: cpuGuidance$6,
	cpuHelperUnavailable: cpuHelperUnavailable$6,
	cpuLiveClock: cpuLiveClock$6,
	cpuManual: cpuManual$6,
	cpuManualHelp: cpuManualHelp$6,
	cpuModeBoot: cpuModeBoot$6,
	cpuMonitorApplying: cpuMonitorApplying$6,
	cpuNeedsDetection: cpuNeedsDetection$6,
	cpuNow: cpuNow$6,
	cpuOcTitle: cpuOcTitle$6,
	cpuOnBoot: cpuOnBoot$6,
	cpuOperationFailed: cpuOperationFailed$6,
	cpuPleaseWait: cpuPleaseWait$6,
	cpuPresetBoardAverage: cpuPresetBoardAverage$6,
	cpuPresetMidPoint: cpuPresetMidPoint$6,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$6,
	cpuScale: cpuScale$6,
	cpuServiceAction: cpuServiceAction$6,
	cpuServiceFailed: cpuServiceFailed$6,
	cpuStatusUnavailable: cpuStatusUnavailable$6,
	cpuTarget: cpuTarget$6,
	cpuTemperature: cpuTemperature$6,
	cpuThermalLimit: cpuThermalLimit$6,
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
	cuKernelAction: cuKernelAction$6,
	cuKernelFailed: cuKernelFailed$6,
	cuKernelManaged: cuKernelManaged$6,
	cuOperationFailed: cuOperationFailed$6,
	current: current$6,
	desktopCode: desktopCode$6,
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
	exitStatus: exitStatus$6,
	external: external$6,
	fan: fan$6,
	fanBalanced: fanBalanced$6,
	fanBoost: fanBoost$6,
	fanCause: fanCause$6,
	fanCurvePoints: fanCurvePoints$6,
	fanDeckyOverride: fanDeckyOverride$6,
	fanDesktopControl: fanDesktopControl$6,
	fanDesktopOverride: fanDesktopOverride$6,
	fanDesktopPresets: fanDesktopPresets$6,
	fanExternalAction: fanExternalAction$6,
	fanExternalFailed: fanExternalFailed$6,
	fanGuidance: fanGuidance$6,
	fanHottest: fanHottest$6,
	fanLivePresets: fanLivePresets$6,
	fanManualControl: fanManualControl$6,
	fanManualShort: fanManualShort$6,
	fanModeCurve: fanModeCurve$6,
	fanModeFirmware: fanModeFirmware$6,
	fanModeFixed: fanModeFixed$6,
	fanModeMix: fanModeMix$6,
	fanOperationFailed: fanOperationFailed$6,
	fanOverview: fanOverview$6,
	fanPresets: fanPresets$6,
	fanPresetsHint: fanPresetsHint$6,
	fanPump: fanPump$6,
	fanPumpFloor: fanPumpFloor$6,
	fanPwmChannel: fanPwmChannel$6,
	fanQuiet: fanQuiet$6,
	fanResume: fanResume$6,
	fanRpmObserved: fanRpmObserved$6,
	fanServiceDrives: fanServiceDrives$6,
	fanSharedFloor: fanSharedFloor$6,
	fanStopped: fanStopped$6,
	fanUnverified: fanUnverified$6,
	fanWiring: fanWiring$6,
	fans: fans$6,
	gameCommunity: gameCommunity$6,
	gameCpuNote: gameCpuNote$6,
	gameCurrent: gameCurrent$6,
	gameNoProfile: gameNoProfile$6,
	gameNotRunning: gameNotRunning$6,
	gameProfileActive: gameProfileActive$6,
	gameProfileApplied: gameProfileApplied$6,
	gameProfileNotApplied: gameProfileNotApplied$6,
	gameProfileRestored: gameProfileRestored$6,
	gameProfileSave: gameProfileSave$6,
	gameProfilesAction: gameProfilesAction$6,
	gameProfilesFailed: gameProfilesFailed$6,
	gameSavedShort: gameSavedShort$6,
	gamesEmpty: gamesEmpty$6,
	gddr6Action: gddr6Action$6,
	gddr6Failed: gddr6Failed$6,
	gddr6LiveButton: gddr6LiveButton$6,
	gddr6LiveLeft: gddr6LiveLeft$6,
	gddr6Monitoring: gddr6Monitoring$6,
	gddr6MonitoringHint: gddr6MonitoringHint$6,
	gddr6Off: gddr6Off$6,
	gddr6PatchButton: gddr6PatchButton$6,
	gddr6PatchConfirm: gddr6PatchConfirm$6,
	gddr6PatchInactive: gddr6PatchInactive$6,
	gddr6PatchOk: gddr6PatchOk$6,
	gddr6PatchTitle: gddr6PatchTitle$6,
	gddr6Patching: gddr6Patching$6,
	gddr6Unavailable: gddr6Unavailable$6,
	governor: governor$6,
	governorConflict: governorConflict$6,
	governorMissing: governorMissing$6,
	governorService: governorService$6,
	governorStopped: governorStopped$6,
	governorUnresponsive: governorUnresponsive$6,
	gpuAction: gpuAction$6,
	gpuActiveRange: gpuActiveRange$6,
	gpuBusyCause: gpuBusyCause$6,
	gpuBusyFailed: gpuBusyFailed$6,
	gpuBusyGuidance: gpuBusyGuidance$6,
	gpuCause: gpuCause$6,
	gpuConflictFailed: gpuConflictFailed$6,
	gpuDbusAction: gpuDbusAction$6,
	gpuDbusCause: gpuDbusCause$6,
	gpuDbusFailed: gpuDbusFailed$6,
	gpuDetails: gpuDetails$6,
	gpuFabricClock: gpuFabricClock$6,
	gpuLive: gpuLive$6,
	gpuMemoryClock: gpuMemoryClock$6,
	gpuOperationFailed: gpuOperationFailed$6,
	gpuRangeAction: gpuRangeAction$6,
	gpuRangeCause: gpuRangeCause$6,
	gpuRangeFailed: gpuRangeFailed$6,
	gpuResets: gpuResets$6,
	gpuResetsHint: gpuResetsHint$6,
	gpuResetsNone: gpuResetsNone$6,
	gpuServiceAction: gpuServiceAction$6,
	gpuServiceFailed: gpuServiceFailed$6,
	gpuSocClock: gpuSocClock$6,
	gpuValidatedRange: gpuValidatedRange$6,
	gpuVerifyFailed: gpuVerifyFailed$6,
	gpuVoltage: gpuVoltage$6,
	gpuVoltageFailed: gpuVoltageFailed$6,
	hardwareAction: hardwareAction$6,
	hardwareFailed: hardwareFailed$6,
	helperAction: helperAction$6,
	helperCause: helperCause$6,
	helperFailed: helperFailed$6,
	hide: hide$6,
	highFrequencyCyanOnly: highFrequencyCyanOnly$6,
	highFrequencyPoints: highFrequencyPoints$6,
	highFrequencyPointsHint: highFrequencyPointsHint$6,
	inputVoltage: inputVoltage$6,
	install: install$6,
	installExactProfile: installExactProfile$6,
	internalAction: internalAction$6,
	internalFailed: internalFailed$6,
	keep: keep$6,
	language: language$6,
	launchCoach: launchCoach$6,
	launchCoachHint: launchCoachHint$6,
	launchCoachNeedsProton: launchCoachNeedsProton$6,
	launchCoachNext: launchCoachNext$6,
	layoutGrid: layoutGrid$6,
	layoutList: layoutList$6,
	likelyCause: likelyCause$6,
	liveRoutingUnchanged: liveRoutingUnchanged$6,
	loadingCpu: loadingCpu$6,
	loadingGpu: loadingGpu$6,
	loadingTopology: loadingTopology$6,
	manualApplyWarning: manualApplyWarning$6,
	memory: memory$6,
	memoryAllocation: memoryAllocation$6,
	memoryAndVideo: memoryAndVideo$6,
	memoryBackingSwap: memoryBackingSwap$6,
	memoryFree: memoryFree$6,
	memoryMonitoring: memoryMonitoring$6,
	memoryVideo: memoryVideo$6,
	mode: mode$6,
	monitoring: monitoring$6,
	more: more$6,
	next: next$6,
	no: no$6,
	noResponseAction: noResponseAction$6,
	noResponseFailed: noResponseFailed$6,
	oberonBusy: oberonBusy$6,
	oberonIdle: oberonIdle$6,
	oberonReady: oberonReady$6,
	operationInProgress: operationInProgress$6,
	panelAppearance: panelAppearance$6,
	panelBack: panelBack$6,
	panelDefaultMonitor: panelDefaultMonitor$6,
	panelEntryView: panelEntryView$6,
	panelHome: panelHome$6,
	panelLastView: panelLastView$6,
	panelMemoryTimeout: panelMemoryTimeout$6,
	panelMinutesLeft: panelMinutesLeft$6,
	panelQuick: panelQuick$6,
	panelResetAppearance: panelResetAppearance$6,
	panelSelected: panelSelected$6,
	panelSensorGroup: panelSensorGroup$6,
	pending: pending$6,
	perGameProfiles: perGameProfiles$6,
	persistent: persistent$6,
	personalization: personalization$6,
	power: power$6,
	privilegeAction: privilegeAction$6,
	privilegeFailed: privilegeFailed$6,
	profileBalanced: profileBalanced$6,
	profileBenchmark: profileBenchmark$6,
	profileGaming: profileGaming$6,
	profileRecovery: profileRecovery$6,
	protocolAction: protocolAction$6,
	protocolCause: protocolCause$6,
	protocolFailed: protocolFailed$6,
	pythonAction: pythonAction$6,
	ramTotal: ramTotal$6,
	ramUsed: ramUsed$6,
	readOnly: readOnly$6,
	refreshInterval: refreshInterval$6,
	refreshIntervalHint: refreshIntervalHint$6,
	remove: remove$6,
	removeGame: removeGame$6,
	reportRecorded: reportRecorded$6,
	reportTarget: reportTarget$6,
	reportsClear: reportsClear$6,
	reportsEmpty: reportsEmpty$6,
	reportsSend: reportsSend$6,
	reportsSendAll: reportsSendAll$6,
	reportsSent: reportsSent$6,
	reportsTab: reportsTab$6,
	requestAction: requestAction$6,
	requestFailed: requestFailed$6,
	restartService: restartService$6,
	restore: restore$6,
	retryGuidance: retryGuidance$6,
	runAutomaticFirst: runAutomaticFirst$6,
	safeCuMinimum: safeCuMinimum$6,
	safeRange: safeRange$6,
	save: save$6,
	savedGames: savedGames$6,
	sensorInventory: sensorInventory$6,
	sensorLayout: sensorLayout$6,
	sensorReading: sensorReading$6,
	serviceNotInstalled: serviceNotInstalled$6,
	serviceRemovedBootProfile: serviceRemovedBootProfile$6,
	serviceRunningBoot: serviceRunningBoot$6,
	serviceRunningNoBoot: serviceRunningNoBoot$6,
	serviceStarting: serviceStarting$6,
	serviceStopped: serviceStopped$6,
	serviceStoppedBoot: serviceStoppedBoot$6,
	settingsTab: settingsTab$6,
	sleepActions: sleepActions$6,
	sleepDescPause: sleepDescPause$6,
	sleepDescS3: sleepDescS3$6,
	sleepDescS4: sleepDescS4$6,
	sleepDiskDesc: sleepDiskDesc$6,
	sleepDiskPlatform: sleepDiskPlatform$6,
	sleepDiskShutdown: sleepDiskShutdown$6,
	sleepDiskStorage: sleepDiskStorage$6,
	sleepEightCores: sleepEightCores$6,
	sleepHibernateDisk: sleepHibernateDisk$6,
	sleepHibernateNow: sleepHibernateNow$6,
	sleepHibernateStatus: sleepHibernateStatus$6,
	sleepInstallHint: sleepInstallHint$6,
	sleepInstant: sleepInstant$6,
	sleepLoading: sleepLoading$6,
	sleepMode: sleepMode$6,
	sleepModePause: sleepModePause$6,
	sleepModeS3: sleepModeS3$6,
	sleepModeS4: sleepModeS4$6,
	sleepModule: sleepModule$6,
	sleepNotInstalled: sleepNotInstalled$6,
	sleepNow: sleepNow$6,
	sleepOff: sleepOff$6,
	sleepPauseNow: sleepPauseNow$6,
	sleepPowerOff: sleepPowerOff$6,
	sleepReady: sleepReady$6,
	sleepRefresh: sleepRefresh$6,
	sleepResumeNow: sleepResumeNow$6,
	sleepShutdownDefault: sleepShutdownDefault$6,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$6,
	sleepShutdownWake: sleepShutdownWake$6,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$6,
	sleepStatus: sleepStatus$6,
	sleepTab: sleepTab$6,
	sleepThreads: sleepThreads$6,
	sleepTitle: sleepTitle$6,
	sleepUnlockedWarn: sleepUnlockedWarn$6,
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
	ttmAction: ttmAction$6,
	ttmApply: ttmApply$6,
	ttmApplyDescription: ttmApplyDescription$6,
	ttmCause: ttmCause$6,
	ttmFailed: ttmFailed$6,
	ttmGttOverride: ttmGttOverride$6,
	ttmHelp: ttmHelp$6,
	ttmKernelDefault: ttmKernelDefault$6,
	ttmLegacy: ttmLegacy$6,
	ttmLimit: ttmLimit$6,
	ttmNextBoot: ttmNextBoot$6,
	ttmNow: ttmNow$6,
	ttmReading: ttmReading$6,
	ttmSetElsewhere: ttmSetElsewhere$6,
	ttmSetElsewhereShort: ttmSetElsewhereShort$6,
	ttmTitle: ttmTitle$6,
	ttmUnavailable: ttmUnavailable$6,
	ttmVramPending: ttmVramPending$6,
	unavailable: unavailable$6,
	unchanged: unchanged$6,
	unknownCause: unknownCause$6,
	unlockFrequencies: unlockFrequencies$6,
	usage: usage$6,
	voltageApplyPoints: voltageApplyPoints$6,
	voltageConfirm: voltageConfirm$6,
	voltageCustom: voltageCustom$6,
	voltageDiscard: voltageDiscard$6,
	voltageGovernor: voltageGovernor$6,
	voltageHint: voltageHint$6,
	voltageLab: voltageLab$6,
	voltageNeedsCyan: voltageNeedsCyan$6,
	vramAction: vramAction$6,
	vramApply: vramApply$6,
	vramApplyDescription: vramApplyDescription$6,
	vramCurrentSize: vramCurrentSize$6,
	vramFailed: vramFailed$6,
	vramPartition: vramPartition$6,
	vramPending: vramPending$6,
	vramRebootRequired: vramRebootRequired$6,
	vramTtmConflict: vramTtmConflict$6,
	vramUnavailable: vramUnavailable$6,
	vrmUnavailable: vrmUnavailable$6,
	waitingForSample: waitingForSample$6,
	yes: yes$6
};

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
var backendFailed$5 = "El backend del plugin tuvo un error inesperado.";
var board$5 = "Placa";
var boardSetup$5 = "Configuración de placa";
var bootAfterRestart$5 = "Se aplica después de reiniciar.";
var bootCh7218Fix$5 = "Corrección de pantalla negra en CH7218";
var bootCh7218Vrr$5 = "Forzar VRR en CH7218";
var bootCuWarning$5 = "Desactiva el servicio CU Live Manager antes de habilitar esta opción. Úsala solo si tu placa es estable con 40 unidades de cómputo.";
var bootDisableHdmi21$5 = "Desactivar HDMI 2.1 y DSC";
var bootDisableMitigations$5 = "Desactivar mitigaciones de seguridad de la CPU";
var bootDisableRelink$5 = "Desactivar recuperación de imagen";
var bootDisableSmt$5 = "Desactivar SMT";
var bootDistro$5 = "Distribución";
var bootDynamicUma$5 = "UMA dinámica";
var bootDynamicUmaOptout$5 = "Desactivar parche UMA dinámica 512 MiB";
var bootExternal$5 = "Configurado fuera de Control Center";
var bootForceDsc$5 = "Forzar DSC en VMM7100";
var bootGddr6$5 = "Cargar el sensor GDDR6 al arrancar";
var bootGddr6Warning$5 = "El sensor GDDR6 comparte el buzón del SMU con Cyan cuando el gobernador usa el modo SMU.";
var bootHdr10$5 = "Carga fija HDR10+ (experimental)";
var bootHdrFormat$5 = "54 dígitos hexadecimales que empiezan por 8b8490.";
var bootIntelIommu$5 = "Parámetro Intel IOMMU (Anti-cheat / EAC)";
var bootIntelIommuWarning$5 = "Configura intel_iommu=on en la línea de comandos del kernel. El hardware AMD ignora este parámetro, pero Easy Anti-Cheat (como Fortnite) exige que esté presente al arrancar. El cambio se aplica tras reiniciar y puede restaurarse desde Control Center.";
var bootInvalidValue$5 = "Revisa el formato del parámetro.";
var bootIommu$5 = "Modo IOMMU estricto (Anti-cheat / EAC)";
var bootIommuWarning$5 = "Configura iommu.passthrough=0 en la línea de comandos del kernel, requerido por Easy Anti-Cheat (como Fortnite) en Linux. Asegúrate de tener instalado el ajuste IOMMU de GPU de Ciphay para que la GPU de la BC-250 siga en modo identity. El cambio se aplica tras reiniciar y puede restaurarse desde Control Center.";
var bootIsUnsupported$5 = "No disponible en el kernel actual";
var bootKexec$5 = "Desactivar kexec al arrancar (Anti-cheat / EAC)";
var bootKexecWarning$5 = "Establece sysctl.kernel.kexec_load_disabled=1 en la línea de comandos del kernel para que el kernel en ejecución no pueda sustituirse mediante kexec. Requerido por Easy Anti-Cheat (como Fortnite) en Linux. El cambio se aplica tras reiniciar y puede restaurarse desde Control Center.";
var bootLoader$5 = "Cargador de arranque";
var bootLoading$5 = "Comprobando parámetros de arranque…";
var bootLockdown$5 = "Bloqueo del kernel · integrity (Anti-cheat / EAC)";
var bootLockdownWarning$5 = "Configura lockdown=integrity en la línea de comandos del kernel para impedir modificaciones del kernel sin firmar, requerido por Easy Anti-Cheat (como Fortnite) en Linux. Nota: mientras esté activo, las escrituras directas con flashrom quedan bloqueadas hasta que lo desactives. El cambio se aplica tras reiniciar y puede restaurarse desde Control Center.";
var bootLsm$5 = "Pila BPF LSM (Ubuntu 26.04 o anterior · EAC)";
var bootLsmWarning$5 = "Configura lsm=landlock,lockdown,yama,integrity,apparmor,bpf en la línea de comandos del kernel. Easy Anti-Cheat Linux v2 lo exige en Ubuntu 26.04 o anterior junto con lockdown=integrity, iommu.passthrough=0 y sysctl.kernel.kexec_load_disabled=1. El cambio se aplica tras reiniciar y puede restaurarse desde Control Center.";
var bootMastag$5 = "Opciones del kernel de MastaG";
var bootMitigationsWarning$5 = "Desactivar las mitigaciones reduce la protección contra vulnerabilidades del procesador.";
var bootMuteMessages$5 = "Ocultar mensajes de arranque";
var bootNonHws$5 = "Usar el planificador de GPU non-HWS";
var bootNvmePollQueues$5 = "Colas de sondeo NVMe (suspensión S3)";
var bootParameters$5 = "Parámetros de arranque";
var bootPendingRestart$5 = "Pendiente de reinicio";
var bootRecheck$5 = "Actualizar parámetros de arranque";
var bootRelink$5 = "Recuperar imagen al arrancar";
var bootRestoreDefault$5 = "Restaurar valor predeterminado";
var bootSmtLive$5 = "SMT ahora (sesión actual)";
var bootSmtLiveNote$5 = "Cambia el multihilo simultáneo al instante sin reiniciar; vuelve al ajuste de arranque en el próximo inicio.";
var bootSmuGuard$5 = "Proteger el SMU al arrancar";
var bootUnlockCu$5 = "Desbloquear 40 unidades de cómputo";
var bootUnsupported$5 = "Esta configuración de arranque no es compatible aquí. Consulta los parámetros de arranque en Escritorio.";
var bootWgpFormat$5 = "Cuatro máscaras hexadecimales, p. ej. 0x1,0x1,0x1,0x1.";
var bootWgpMask$5 = "Máscara selectiva de CU";
var busyAction$5 = "Espera a que termine la operación, actualiza y vuelve a intentarlo una vez.";
var busyCause$5 = "Una acción anterior, un flujo de Escritorio o un toolkit externo mantiene ocupado el hardware.";
var busyFailed$5 = "Todavía hay otra operación de BC250 en ejecución.";
var cancel$5 = "Cancelar";
var channel$5 = "Canal PWM";
var close$5 = "Cerrar";
var communityAppliedAll$5 = "Configuración comunitaria aplicada para {game}.";
var communityAppliedLaunch$5 = "Opciones de lanzamiento actualizadas en Steam para este juego.";
var communityAppliedProton$5 = "Versión de Proton establecida en {tool}.";
var communityAppliedRadv$5 = "Override RADV (~/.drirc) activo";
var communityApplyAll$5 = "Aplicar fix";
var communityApplyLaunch$5 = "Aplicar opciones";
var communityApplyProton$5 = "Usar Proton";
var communityBackToList$5 = "Ver juegos";
var communityFrameGen$5 = "Frame Gen";
var communityFrameGenOn$5 = "Activada";
var communityMastagHint$5 = "Proton MastaG aplica los ajustes coincidentes automáticamente al iniciar el juego.";
var communityMastagTitle$5 = "Preset de Proton MastaG";
var communityModeAll$5 = "Todo";
var communityModeAuto$5 = "Auto";
var communityModeMatching$5 = "Coinc.";
var communityModeOff$5 = "Off";
var communityNoCompatibleInstalled$5 = "Ningún juego instalado coincide aún con los catálogos.";
var communityOverlayChoice$5 = "Conservar selección de la superposición";
var communityPresets$5 = "Presets comunitarios";
var communityPresetsEmpty$5 = "No se encontraron presets comunitarios para este juego.";
var communityPresetsNotLoaded$5 = "Catálogos sin descargar. Actualiza para comprobar presets de MastaG y de la comunidad.";
var communityPresetsPartial$5 = "No se pudo actualizar: {sources}. Se conservan los datos en caché.";
var communityPresetsRefresh$5 = "Actualizar catálogos";
var communityPresetsRefreshing$5 = "Actualizando…";
var communityPresetsUpdated$5 = "Catálogos actualizados.";
var communityRestore$5 = "Restaurar";
var communityRestored$5 = "Se limpiaron las correcciones comunitarias de este juego.";
var communitySelectInstalled$5 = "Juegos instalados compatibles";
var communitySteamApiUnavailable$5 = "La API de Steam no está disponible aquí. Regla RADV guardada; aplica las opciones de Steam desde Modo Escritorio.";
var communityUpscaler$5 = "Escalador";
var compatApply$5 = "Aplicar compatibilidad";
var compatConfirm$5 = "Cyan se reinicia para aplicarlo. Si respondía, se restaura tu rango de frecuencia actual.";
var compatFixFrequency$5 = "Corregir frecuencias";
var compatFixMetrics$5 = "Corregir métricas";
var compatHint$5 = "Tocalo sólo si las lecturas de arriba se ven mal.";
var compatNeedsCyan$5 = "Instala Cyan (o detén Oberon) desde Modo Escritorio para cambiar esto.";
var compatProcessWarning$5 = "La lectura process recorre cada archivo abierto de cada programa. Con un juego abierto, Cyan deja de responder: el rango, los puntos +2000 MHz y el laboratorio de voltaje no funcionan hasta que el juego se cierra. busy-flag es la opción predeterminada.";
var compatSetMethod$5 = "Método del governor";
var compatStaged$5 = "Cyan no está en ejecución: el cambio se guarda y Cyan se reinicia con él (si está habilitado) o lo usará en su próximo arranque.";
var compatTemperature$5 = "LECTURA DE TEMPERATURA";
var compatTitle$5 = "Compatibilidad";
var compatUsage$5 = "Lectura de uso";
var compute$5 = "COMPUTE UNITS";
var contextAction$5 = "Usa BC250 Control Center en Modo Escritorio en este sistema.";
var contextFailed$5 = "Este sistema no puede ejecutar Quick Access.";
var controller$5 = "Controlador";
var copied$5 = "Detalles copiados";
var copyDetails$5 = "Copiar detalles";
var copyFailed$5 = "Copiar no está disponible aquí";
var couchApply$5 = "Aplicar perfil";
var couchMemoryTitle$5 = "Perfiles de memoria de Couch 250";
var couchRestore$5 = "Restaurar ajustes previos";
var cpuApplyAuto$5 = "Aplicar OC · escala automática";
var cpuApplyManual$5 = "Aplicar OC · escala manual";
var cpuApplying$5 = "Aplicando overclock de CPU";
var cpuCause$5 = "El detector, la dependencia stress, el helper SMU o el perfil elegido no terminaron de forma segura.";
var cpuCoreLabel$5 = "Núcleo";
var cpuCoreLocked$5 = "Bloqueado";
var cpuCoresSummary$5 = "{active}/{total} núcleos · {threads} hilos";
var cpuDetectHelp$5 = "Calibra bajo carga y aplica el resultado exacto";
var cpuDetected$5 = "Configuración detectada";
var cpuEstimatedVid$5 = "VID estimado";
var cpuFrequency$5 = "Frecuencia objetivo";
var cpuGuidance$5 = "Revisa el perfil validado en Modo Escritorio.";
var cpuHelperUnavailable$5 = "El helper CPU protegido no está disponible.";
var cpuLiveClock$5 = "Frecuencia en vivo";
var cpuManual$5 = "Escala manual";
var cpuManualHelp$5 = "Requiere una detección automática de esta frecuencia";
var cpuModeBoot$5 = "Servicio de arranque";
var cpuMonitorApplying$5 = "Espera un momento: se está aplicando y probando el OC de CPU a {target} MHz. Vigila las temperaturas mientras dura.";
var cpuNeedsDetection$5 = "Ejecuta la detección temporal antes de aplicar o guardar un perfil.";
var cpuNow$5 = "Frecuencia actual";
var cpuOcTitle$5 = "Overclock";
var cpuOnBoot$5 = "Aplicado al arrancar";
var cpuOperationFailed$5 = "Falló la operación de CPU.";
var cpuPleaseWait$5 = "Espera un momento · la prueba está ejecutándose";
var cpuPresetBoardAverage$5 = "Placa promedio";
var cpuPresetMidPoint$5 = "Punto medio";
var cpuPresetSafeMaximum$5 = "Máximo seguro";
var cpuScale$5 = "Escala SMU";
var cpuServiceAction$5 = "Instálalo solo después de que el perfil exacto pase su prueba en vivo en este arranque.";
var cpuServiceFailed$5 = "El servicio de arranque de la CPU no cambió.";
var cpuStatusUnavailable$5 = "No se pudo leer el estado protegido de CPU.";
var cpuTarget$5 = "Objetivo";
var cpuTemperature$5 = "Temperatura";
var cpuThermalLimit$5 = "Límite térmico";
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
var cuKernelAction$5 = "Desactiva el desbloqueo de CU del kernel en Modo Escritorio para cambiar el enrutado aquí.";
var cuKernelFailed$5 = "El kernel gestiona las Compute Units.";
var cuKernelManaged$5 = "El kernel BC-250 gestiona las Compute Units (bc250_cc_write_mode=3) y las desbloqueó todas al arrancar. Esta pestaña es de solo lectura; desactiva el desbloqueo por kernel en Modo Escritorio para cambiar el enrutado.";
var cuOperationFailed$5 = "Falló la operación de CU.";
var current$5 = "ACTUAL";
var desktopCode$5 = "Código de escritorio";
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
var exitStatus$5 = "Estado de salida";
var external$5 = "La topología cambió fuera de Quick Access.";
var fan$5 = "VENTILADOR";
var fanBalanced$5 = "Equilibrado";
var fanBoost$5 = "Intenso";
var fanCause$5 = "El driver NCT, la ruta hwmon, el canal PWM o la verificación de escritura no están disponibles.";
var fanCurvePoints$5 = "Curva · {count} puntos";
var fanDeckyOverride$5 = "Control temporal de Decky";
var fanDesktopControl$5 = "Siguiendo al Escritorio";
var fanDesktopOverride$5 = "Cambio manual desde Escritorio";
var fanDesktopPresets$5 = "Perfiles de Escritorio";
var fanExternalAction$5 = "Primero recupera el control en la página Ventiladores del escritorio.";
var fanExternalFailed$5 = "El ventilador está cedido a otro programa.";
var fanGuidance$5 = "Devuelve el canal a Automático y vuelve a intentarlo.";
var fanHottest$5 = "Sensor más caliente";
var fanLivePresets$5 = "Perfiles temporales";
var fanManualControl$5 = "Control manual por PWM";
var fanManualShort$5 = "PWM manual";
var fanModeCurve$5 = "Curva";
var fanModeFirmware$5 = "BIOS";
var fanModeFixed$5 = "Fija";
var fanModeMix$5 = "Mezcla";
var fanOperationFailed$5 = "Falló la operación del ventilador.";
var fanOverview$5 = "Resumen";
var fanPresets$5 = "Preajustes";
var fanPresetsHint$5 = "Cada preajuste ajusta a la vez los ventiladores del sistema activos, nunca PWM2 ni un conector marcado como bomba. Las velocidades empiezan en 20 %.";
var fanPump$5 = "Bomba";
var fanPumpFloor$5 = "Este conector mueve una bomba: nunca baja del 30 %.";
var fanPwmChannel$5 = "Conectores de ventilador";
var fanQuiet$5 = "Silencio";
var fanResume$5 = "Reanudar servicio de ventiladores";
var fanRpmObserved$5 = "RPM observadas";
var fanServiceDrives$5 = "El servicio de ventiladores del escritorio controla este conector. Una velocidad puesta aquí lo pausa hasta que lo reanudes.";
var fanSharedFloor$5 = "Decky aplica un mínimo del 20 % en los perfiles de velocidad fija.";
var fanStopped$5 = "Ventilador detenido";
var fanUnverified$5 = "cableado sin verificar";
var fanWiring$5 = "PWM 2 es el canal predeterminado; confirma el cableado de bomba/ventilador antes de aplicar una velocidad manual.";
var fans$5 = "Ventiladores";
var gameCommunity$5 = "Comunidad";
var gameCpuNote$5 = "La CPU mantiene su ajuste actual: su overclock solo es fiable tras una prueba de estrés, que no puede ejecutarse cada vez que abres un juego.";
var gameCurrent$5 = "En juego";
var gameNoProfile$5 = "Sin perfil: usa tu configuración actual";
var gameNotRunning$5 = "Abre un juego para asignarle su propio perfil de GPU y ventiladores.";
var gameProfileActive$5 = "ACTIVO";
var gameProfileApplied$5 = "Perfil del juego aplicado";
var gameProfileNotApplied$5 = "No se aplicó el perfil del juego";
var gameProfileRestored$5 = "Se restauró tu configuración anterior";
var gameProfileSave$5 = "Guardar para este juego";
var gameProfilesAction$5 = "Quita un juego que ya no uses y vuelve a guardar.";
var gameProfilesFailed$5 = "No se guardó el perfil por juego.";
var gameSavedShort$5 = "Guardados";
var gamesEmpty$5 = "Aún no hay juegos guardados.";
var gddr6Action$5 = "Necesita firmware P3.0 y un gobernador de GPU que ya haya terminado de arrancar.";
var gddr6Failed$5 = "No se aplicó el parche de temperatura GDDR6.";
var gddr6LiveButton$5 = "Monitorizar en vivo";
var gddr6LiveLeft$5 = "En vivo · quedan {minutes} min";
var gddr6Monitoring$5 = "Monitoreo de GDDR6";
var gddr6MonitoringHint$5 = "Lee la temperatura de cada chip de memoria a través de la SMU mientras esté encendido, 10 minutos como máximo; luego se apaga solo, como en la app de escritorio. La SMU la comparten el governor de GPU y el OC de CPU.";
var gddr6Off$5 = "Monitoreo apagado";
var gddr6PatchButton$5 = "Aplicar parche GDDR6 (este arranque)";
var gddr6PatchConfirm$5 = "Escribe en la SMU el parche revisado de bc250-memory-temperature para poder leer las temperaturas de la memoria, hasta el próximo reinicio. Es ingeniería inversa y, según su propio autor, no está totalmente verificado: un estado incorrecto podría alterar el tráfico de la GDDR6 y causar inestabilidad o un cuelgue. Solo para firmware P3.0; espera si el governor de GPU está arrancando.";
var gddr6PatchInactive$5 = "El parche GDDR6 no está aplicado en este arranque.";
var gddr6PatchOk$5 = "Aplicar parche";
var gddr6PatchTitle$5 = "¿Aplicar el parche de temperatura GDDR6?";
var gddr6Patching$5 = "Aplicando el parche GDDR6…";
var gddr6Unavailable$5 = "No detectado · aplica primero el parche SMU desde el modo Escritorio.";
var governor$5 = "Gobernador";
var governorConflict$5 = "Cyan y Oberon están activos. Detén uno desde Modo Escritorio.";
var governorMissing$5 = "Activa Cyan u Oberon desde Modo Escritorio.";
var governorService$5 = "Servicio del gobernador";
var governorStopped$5 = "El servicio del governor no está en ejecución. Usa Activar servicio abajo.";
var governorUnresponsive$5 = "Cyan no responde (la lectura de uso \"process\" lo bloquea con un juego abierto). Los controles de rango fallarán hasta que responda; cambia Lectura de uso a busy-flag.";
var gpuAction$5 = "Actualiza el estado de GPU y verifica el governor activo en Modo Escritorio.";
var gpuActiveRange$5 = "Rango activo";
var gpuBusyCause$5 = "La GPU no está en el estado de reposo requerido para este cambio de Oberon.";
var gpuBusyFailed$5 = "La GPU no está en reposo.";
var gpuBusyGuidance$5 = "Espera a que la GPU vuelva a 1000 MHz y reintenta.";
var gpuCause$5 = "El governor activo o el estado vivo del hardware no verificó el cambio solicitado.";
var gpuConflictFailed$5 = "Cyan y Oberon están activos a la vez.";
var gpuDbusAction$5 = "En Modo Escritorio deja un solo governor activo y espera a que D-Bus indique Conectado.";
var gpuDbusCause$5 = "Cyan está detenido, iniciando, mal configurado o en conflicto con Oberon.";
var gpuDbusFailed$5 = "Los controles del governor de GPU todavía no están listos.";
var gpuDetails$5 = "Detalles";
var gpuFabricClock$5 = "Reloj de fabric";
var gpuLive$5 = "GPU en vivo";
var gpuMemoryClock$5 = "Reloj de memoria";
var gpuOperationFailed$5 = "Falló la operación de GPU.";
var gpuRangeAction$5 = "Actualiza y elige uno de los perfiles o puntos seguros de GPU mostrados.";
var gpuRangeCause$5 = "El punto solicitado queda fuera de la tabla segura informada por el governor activo.";
var gpuRangeFailed$5 = "El rango de GPU seleccionado no es compatible ahora.";
var gpuResets$5 = "Reinicios de GPU";
var gpuResetsHint$5 = "El registro del kernel muestra que la GPU se colgó desde que arrancó el equipo. Los detalles están en GPU › Detalles.";
var gpuResetsNone$5 = "Ninguno desde el arranque";
var gpuServiceAction$5 = "En Modo Escritorio, deja un solo gobernador activado y revisa el estado de su servicio.";
var gpuServiceFailed$5 = "El servicio del gobernador de GPU no cambió.";
var gpuSocClock$5 = "Reloj del SoC";
var gpuValidatedRange$5 = "Rango validado";
var gpuVerifyFailed$5 = "La GPU no confirmó el cambio.";
var gpuVoltage$5 = "Voltaje";
var gpuVoltageFailed$5 = "La curva de voltaje de la GPU no se cambió.";
var hardwareAction$5 = "Reinicia con el kernel BC250 y comprueba que la GPU (1002:13fe) aparece.";
var hardwareFailed$5 = "No se detectó el hardware BC-250.";
var helperAction$5 = "Reinstala BC250 Control Center desde Modo Escritorio y repara Quick Access.";
var helperCause$5 = "El helper no existe, no pertenece a root o puede ser modificado por otro usuario.";
var helperFailed$5 = "El helper protegido de BC250 falta o no es seguro.";
var hide$5 = "Ocultar detalles";
var highFrequencyCyanOnly$5 = "Disponible solo con el gobernador Cyan activo.";
var highFrequencyPoints$5 = "Puntos TOML por encima de 2000 MHz";
var highFrequencyPointsHint$5 = "Experimental. No garantiza estabilidad y puede colgar la pantalla o el sistema. Esto solo edita el archivo TOML; no cambia el rango de GPU en vivo.";
var inputVoltage$5 = "Entrada";
var install$5 = "Instalar servicio";
var installExactProfile$5 = "Se instalará exactamente el perfil aplicado y verificado en este arranque.";
var internalAction$5 = "Inténtalo una vez más; si se repite, copia los detalles para soporte.";
var internalFailed$5 = "El helper se detuvo de forma inesperada.";
var keep$5 = "Conservar objetivo";
var language$5 = "Idioma";
var launchCoach$5 = "Asistente de primer arranque";
var launchCoachHint$5 = "Ofrece configurar un juego compatible la primera vez que lo inicias.";
var launchCoachNeedsProton$5 = "Elige un Proton de MastaG instalado para usar estas opciones gráficas.";
var launchCoachNext$5 = "Los ajustes guardados se aplican la próxima vez que inicies el juego.";
var layoutGrid$5 = "Cuadrícula";
var layoutList$5 = "Lista";
var likelyCause$5 = "Causa probable";
var liveRoutingUnchanged$5 = "El ruteo vivo no cambiará.";
var loadingCpu$5 = "Leyendo helper y telemetría de CPU…";
var loadingGpu$5 = "Leyendo estado de la GPU…";
var loadingTopology$5 = "Leyendo topología WGP…";
var manualApplyWarning$5 = "Se prueba con estrés como en escritorio: pasos de 100 MHz hasta la frecuencia detectada con esta escala fija (1–2 min aprox.). Si un paso falla, se restaura el perfil detectado. Vigila la temperatura antes de instalar el servicio.";
var memory$5 = "MEMORIA";
var memoryAllocation$5 = "Asignación";
var memoryAndVideo$5 = "Memoria y video";
var memoryBackingSwap$5 = "Swap en disco";
var memoryFree$5 = "Disponible";
var memoryMonitoring$5 = "Monitoreo de memoria";
var memoryVideo$5 = "Gráficos";
var mode$5 = "Modo";
var monitoring$5 = "Monitorización";
var more$5 = "Más frecuencias";
var next$5 = "Siguiente paso";
var no$5 = "No";
var noResponseAction$5 = "Cierra y vuelve a abrir Quick Access; si se repite, reinicia Decky Loader.";
var noResponseFailed$5 = "El backend del plugin no respondió.";
var oberonBusy$5 = "Espera a que la GPU vuelva a 1000 MHz";
var oberonIdle$5 = "Cambios solo en reposo";
var oberonReady$5 = "Listo para cambiar";
var operationInProgress$5 = "Hay una operación en curso; el estado de GPU/CU se retoma cuando termine.";
var panelAppearance$5 = "Apariencia";
var panelBack$5 = "Volver";
var panelDefaultMonitor$5 = "Grupo de sensores inicial";
var panelEntryView$5 = "Abrir el acceso rápido en";
var panelHome$5 = "Menú principal";
var panelLastView$5 = "Última sección";
var panelMemoryTimeout$5 = "Duración de la lectura GDDR6";
var panelMinutesLeft$5 = "Quedan {minutes} min";
var panelQuick$5 = "Acceso rápido";
var panelResetAppearance$5 = "Restablecer apariencia";
var panelSelected$5 = "Seleccionado";
var panelSensorGroup$5 = "Grupo de sensores";
var pending$5 = "pendiente";
var perGameProfiles$5 = "Perfiles por juego";
var persistent$5 = "Persistente";
var personalization$5 = "Personalización";
var power$5 = "ENERGÍA";
var privilegeAction$5 = "Reinicia Decky Loader; si se repite, reinstala Quick Access desde Modo Escritorio.";
var privilegeFailed$5 = "Quick Access no se está ejecutando con permisos de root.";
var profileBalanced$5 = "Equilibrado";
var profileBenchmark$5 = "Benchmark";
var profileGaming$5 = "Juegos";
var profileRecovery$5 = "Recuperación";
var protocolAction$5 = "Repara Quick Access en Modo Escritorio y reinicia Decky Loader.";
var protocolCause$5 = "Solo se actualizó una parte de BC250 Control Center o Decky mantuvo un proceso antiguo del plugin.";
var protocolFailed$5 = "Quick Access y su helper tienen versiones diferentes.";
var pythonAction$5 = "El helper necesita Python 3.11 o posterior; actualiza el sistema y reinstala desde Modo Escritorio.";
var ramTotal$5 = "RAM total";
var ramUsed$5 = "RAM usada";
var readOnly$5 = "solo lectura";
var refreshInterval$5 = "Intervalo de actualización";
var refreshIntervalHint$5 = "Controla cada cuánto se actualizan la pestaña Monitorización y los sensores GDDR6. No afecta la velocidad al aplicar un cambio.";
var remove$5 = "Eliminar servicio";
var removeGame$5 = "Quitar";
var reportRecorded$5 = "Registrado el";
var reportTarget$5 = "Acción / destino";
var reportsClear$5 = "Limpiar";
var reportsEmpty$5 = "No hay errores registrados.";
var reportsSend$5 = "Enviar reporte";
var reportsSendAll$5 = "Enviar todos";
var reportsSent$5 = "Reporte enviado: {id}";
var reportsTab$5 = "Reportes";
var requestAction$5 = "Cierra y vuelve a abrir Quick Access, y elige uno de los valores mostrados.";
var requestFailed$5 = "El panel pidió un valor que no se ofrece.";
var restartService$5 = "Reiniciar servicio";
var restore$5 = "Restaurar estado vivo";
var retryGuidance$5 = "Espera unos segundos y vuelve a intentarlo.";
var runAutomaticFirst$5 = "Ejecuta primero la escala automática";
var safeCuMinimum$5 = "Quick Access mantiene un mínimo seguro de 24 CU.";
var safeRange$5 = "rango validado";
var save$5 = "Guardar selección";
var savedGames$5 = "Juegos guardados";
var sensorInventory$5 = "Inventario de sensores del kernel";
var sensorLayout$5 = "Vista de sensores";
var sensorReading$5 = "Leyendo sensores…";
var serviceNotInstalled$5 = "No hay ningún servicio de gobernador instalado. Prepara uno desde Modo Escritorio.";
var serviceRemovedBootProfile$5 = "Se elimina el servicio; el perfil detectado se conserva durante este arranque.";
var serviceRunningBoot$5 = "En ejecución · inicia con el sistema";
var serviceRunningNoBoot$5 = "En ejecución · no inicia con el sistema";
var serviceStarting$5 = "Arrancando o fallando al arrancar · reintentando";
var serviceStopped$5 = "Detenido · desactivado al iniciar";
var serviceStoppedBoot$5 = "Detenido · activo al iniciar";
var settingsTab$5 = "Configuración";
var sleepActions$5 = "ACCIONES RÁPIDAS";
var sleepDescPause$5 = "Pausa rápida: congela el juego (SIGSTOP), silencia el audio, pone el televisor en espera y reduce la velocidad de los ventiladores (protección a 65 °C). Reanudación instantánea con todos los núcleos.";
var sleepDescS3$5 = "ACPI S3 (~10 W): se suspende en menos de 1 s y se reanuda en unos 6–15 s. Conserva el juego y la sesión.";
var sleepDescS4$5 = "Hibernación S4 (~5,5 W): guarda la RAM en disco y apaga el equipo. Conserva todos los núcleos desbloqueados.";
var sleepDiskDesc$5 = "Elige «Apagado» si el modo «Plataforma» de ACPI deja encendidos los ventiladores o los LED tras hibernar.";
var sleepDiskPlatform$5 = "Plataforma";
var sleepDiskShutdown$5 = "Apagado";
var sleepDiskStorage$5 = "En disco";
var sleepEightCores$5 = "8 núcleos";
var sleepHibernateDisk$5 = "APAGADO DE HIBERNACIÓN S4";
var sleepHibernateNow$5 = "Hibernar (S4)";
var sleepHibernateStatus$5 = "Hibernación S4";
var sleepInstallHint$5 = "Instálalo desde BC250 Control Center → Ajustes adicionales → Compatibilidad → Sistema.";
var sleepInstant$5 = "Instantánea";
var sleepLoading$5 = "Comprobando la suspensión…";
var sleepMode$5 = "MODO DEL BOTÓN SUSPENDER";
var sleepModePause$5 = "Pausa";
var sleepModeS3$5 = "S3";
var sleepModeS4$5 = "S4";
var sleepModule$5 = "Módulo bc250_pm";
var sleepNotInstalled$5 = "No hay ningún proveedor de suspensión instalado";
var sleepNow$5 = "Suspender";
var sleepOff$5 = "Inactivo";
var sleepPauseNow$5 = "Pausa rápida";
var sleepPowerOff$5 = "COMPORTAMIENTO AL APAGAR";
var sleepReady$5 = "Listo";
var sleepRefresh$5 = "Actualizar estado";
var sleepResumeNow$5 = "Reanudar pausa";
var sleepShutdownDefault$5 = "Normal";
var sleepShutdownDefaultDesc$5 = "Apagado S5 normal con GPE desactivado (evita encendidos espontáneos).";
var sleepShutdownWake$5 = "Activación por USB";
var sleepShutdownWakeDesc$5 = "Usa S4 con zram (~5 W). Puedes encender la placa con un mando con cable o un receptor de 2,4 GHz en un puerto azul USB 3.0.";
var sleepStatus$5 = "ESTADO DEL ARRANQUE";
var sleepTab$5 = "Suspensión";
var sleepThreads$5 = "Hilos de CPU";
var sleepTitle$5 = "SUSPENSIÓN NATIVA";
var sleepUnlockedWarn$5 = "Con 8 núcleos desbloqueados, S3 vuelve con 6 hasta el próximo reinicio. Usa S4 o Pausa rápida para mantener los 8.";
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
var ttmAction$5 = "Lee el motivo bajo Límite de memoria GPU y reintenta cuando el gestor de arranque o rpm-ostree esté libre.";
var ttmApply$5 = "Aplicar límite";
var ttmApplyDescription$5 = "Se guarda como argumento de arranque del kernel, el mismo que usa la aplicación de escritorio. En Bazzite, rpm-ostree crea un nuevo despliegue y puede tardar un minuto.";
var ttmCause$5 = "Este sistema no puede conservar el argumento de arranque, otra herramienta ya fijó el límite, o el gestor de arranque o rpm-ostree rechazó el cambio.";
var ttmFailed$5 = "No se pudo cambiar el límite de memoria GPU.";
var ttmGttOverride$5 = "amdgpu.gttsize={value} está fijado y anula este límite; quítalo primero.";
var ttmHelp$5 = "Cuánta memoria del sistema puede usar la GPU además de su VRAM (GTT). Los juegos que se quedan sin VRAM la usan.";
var ttmKernelDefault$5 = "Valor del kernel";
var ttmLegacy$5 = "Una versión anterior de Control Center vuelve a aplicar un límite en cada arranque; aplica o restaura una vez para pasarlo al argumento de arranque.";
var ttmLimit$5 = "Límite TTM";
var ttmNextBoot$5 = "Próximo arranque";
var ttmNow$5 = "GTT ahora";
var ttmReading$5 = "Leyendo el límite de memoria GPU…";
var ttmSetElsewhere$5 = "Este límite se fijó fuera de Control Center y se deja como está.";
var ttmSetElsewhereShort$5 = "fijado por otro";
var ttmTitle$5 = "LÍMITE DE MEMORIA GPU";
var ttmUnavailable$5 = "En este sistema no se puede fijar el límite de memoria GPU.";
var ttmVramPending$5 = "Hay un nuevo tamaño de VRAM pendiente: el próximo arranque tendrá {size} de memoria del sistema, así que no se ofrecen límites mayores.";
var unavailable$5 = "no disponible";
var unchanged$5 = "Sin cambios";
var unknownCause$5 = "Quick Access recibió un fallo que todavía no coincide con un componente conocido.";
var unlockFrequencies$5 = "Desbloquear frecuencias";
var usage$5 = "Uso";
var voltageApplyPoints$5 = "Aplicar puntos";
var voltageConfirm$5 = "El gobernador Cyan se reinicia para leer la nueva curva y luego se restaura tu rango de frecuencia actual. Prueba la estabilidad antes de confiar en ella.";
var voltageCustom$5 = "Personalizado";
var voltageDiscard$5 = "Descartar";
var voltageGovernor$5 = "Gobernador";
var voltageHint$5 = "Solo suma voltaje a los puntos desde 2000 MHz. Abajo puedes ajustar un punto en pasos de 5 mV; el valor del gobernador es el mínimo.";
var voltageLab$5 = "Laboratorio de voltaje";
var voltageNeedsCyan$5 = "Inicia el gobernador Cyan para cambiar su curva de voltaje.";
var vramAction$5 = "Elige uno de los tamaños ofrecidos; si se repite, aplícalo desde Modo Escritorio.";
var vramApply$5 = "Aplicar VRAM";
var vramApplyDescription$5 = "Escribe la asignación de VRAM directamente en la CMOS. La velocidad de reloj y los tiempos de memoria no se modifican.";
var vramCurrentSize$5 = "Tamaño actual";
var vramFailed$5 = "No se pudo cambiar el tamaño de VRAM.";
var vramPartition$5 = "PARTICIÓN DE VRAM";
var vramPending$5 = "Cambio pendiente";
var vramRebootRequired$5 = "Se aplica tras el próximo reinicio.";
var vramTtmConflict$5 = "El límite de memoria GPU fijado para el próximo arranque ({limit}) es mayor que los {size} de memoria del sistema que deja este tamaño de VRAM. Bájalo después.";
var vramUnavailable$5 = "La partición de VRAM no está disponible en este sistema.";
var vrmUnavailable$5 = "No detectado · revisa la guía del sensor de alimentación.";
var waitingForSample$5 = "Esperando una lectura";
var yes$5 = "Sí";
var es = {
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
	backendFailed: backendFailed$5,
	board: board$5,
	boardSetup: boardSetup$5,
	bootAfterRestart: bootAfterRestart$5,
	bootCh7218Fix: bootCh7218Fix$5,
	bootCh7218Vrr: bootCh7218Vrr$5,
	bootCuWarning: bootCuWarning$5,
	bootDisableHdmi21: bootDisableHdmi21$5,
	bootDisableMitigations: bootDisableMitigations$5,
	bootDisableRelink: bootDisableRelink$5,
	bootDisableSmt: bootDisableSmt$5,
	bootDistro: bootDistro$5,
	bootDynamicUma: bootDynamicUma$5,
	bootDynamicUmaOptout: bootDynamicUmaOptout$5,
	bootExternal: bootExternal$5,
	bootForceDsc: bootForceDsc$5,
	bootGddr6: bootGddr6$5,
	bootGddr6Warning: bootGddr6Warning$5,
	bootHdr10: bootHdr10$5,
	bootHdrFormat: bootHdrFormat$5,
	bootIntelIommu: bootIntelIommu$5,
	bootIntelIommuWarning: bootIntelIommuWarning$5,
	bootInvalidValue: bootInvalidValue$5,
	bootIommu: bootIommu$5,
	bootIommuWarning: bootIommuWarning$5,
	bootIsUnsupported: bootIsUnsupported$5,
	bootKexec: bootKexec$5,
	bootKexecWarning: bootKexecWarning$5,
	bootLoader: bootLoader$5,
	bootLoading: bootLoading$5,
	bootLockdown: bootLockdown$5,
	bootLockdownWarning: bootLockdownWarning$5,
	bootLsm: bootLsm$5,
	bootLsmWarning: bootLsmWarning$5,
	bootMastag: bootMastag$5,
	bootMitigationsWarning: bootMitigationsWarning$5,
	bootMuteMessages: bootMuteMessages$5,
	bootNonHws: bootNonHws$5,
	bootNvmePollQueues: bootNvmePollQueues$5,
	bootParameters: bootParameters$5,
	bootPendingRestart: bootPendingRestart$5,
	bootRecheck: bootRecheck$5,
	bootRelink: bootRelink$5,
	bootRestoreDefault: bootRestoreDefault$5,
	bootSmtLive: bootSmtLive$5,
	bootSmtLiveNote: bootSmtLiveNote$5,
	bootSmuGuard: bootSmuGuard$5,
	bootUnlockCu: bootUnlockCu$5,
	bootUnsupported: bootUnsupported$5,
	bootWgpFormat: bootWgpFormat$5,
	bootWgpMask: bootWgpMask$5,
	busyAction: busyAction$5,
	busyCause: busyCause$5,
	busyFailed: busyFailed$5,
	cancel: cancel$5,
	channel: channel$5,
	close: close$5,
	communityAppliedAll: communityAppliedAll$5,
	communityAppliedLaunch: communityAppliedLaunch$5,
	communityAppliedProton: communityAppliedProton$5,
	communityAppliedRadv: communityAppliedRadv$5,
	communityApplyAll: communityApplyAll$5,
	communityApplyLaunch: communityApplyLaunch$5,
	communityApplyProton: communityApplyProton$5,
	communityBackToList: communityBackToList$5,
	communityFrameGen: communityFrameGen$5,
	communityFrameGenOn: communityFrameGenOn$5,
	communityMastagHint: communityMastagHint$5,
	communityMastagTitle: communityMastagTitle$5,
	communityModeAll: communityModeAll$5,
	communityModeAuto: communityModeAuto$5,
	communityModeMatching: communityModeMatching$5,
	communityModeOff: communityModeOff$5,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled$5,
	communityOverlayChoice: communityOverlayChoice$5,
	communityPresets: communityPresets$5,
	communityPresetsEmpty: communityPresetsEmpty$5,
	communityPresetsNotLoaded: communityPresetsNotLoaded$5,
	communityPresetsPartial: communityPresetsPartial$5,
	communityPresetsRefresh: communityPresetsRefresh$5,
	communityPresetsRefreshing: communityPresetsRefreshing$5,
	communityPresetsUpdated: communityPresetsUpdated$5,
	communityRestore: communityRestore$5,
	communityRestored: communityRestored$5,
	communitySelectInstalled: communitySelectInstalled$5,
	communitySteamApiUnavailable: communitySteamApiUnavailable$5,
	communityUpscaler: communityUpscaler$5,
	compatApply: compatApply$5,
	compatConfirm: compatConfirm$5,
	compatFixFrequency: compatFixFrequency$5,
	compatFixMetrics: compatFixMetrics$5,
	compatHint: compatHint$5,
	compatNeedsCyan: compatNeedsCyan$5,
	compatProcessWarning: compatProcessWarning$5,
	compatSetMethod: compatSetMethod$5,
	compatStaged: compatStaged$5,
	compatTemperature: compatTemperature$5,
	compatTitle: compatTitle$5,
	compatUsage: compatUsage$5,
	compute: compute$5,
	contextAction: contextAction$5,
	contextFailed: contextFailed$5,
	controller: controller$5,
	copied: copied$5,
	copyDetails: copyDetails$5,
	copyFailed: copyFailed$5,
	couchApply: couchApply$5,
	couchMemoryTitle: couchMemoryTitle$5,
	couchRestore: couchRestore$5,
	cpuApplyAuto: cpuApplyAuto$5,
	cpuApplyManual: cpuApplyManual$5,
	cpuApplying: cpuApplying$5,
	cpuCause: cpuCause$5,
	cpuCoreLabel: cpuCoreLabel$5,
	cpuCoreLocked: cpuCoreLocked$5,
	cpuCoresSummary: cpuCoresSummary$5,
	cpuDetectHelp: cpuDetectHelp$5,
	cpuDetected: cpuDetected$5,
	cpuEstimatedVid: cpuEstimatedVid$5,
	cpuFrequency: cpuFrequency$5,
	cpuGuidance: cpuGuidance$5,
	cpuHelperUnavailable: cpuHelperUnavailable$5,
	cpuLiveClock: cpuLiveClock$5,
	cpuManual: cpuManual$5,
	cpuManualHelp: cpuManualHelp$5,
	cpuModeBoot: cpuModeBoot$5,
	cpuMonitorApplying: cpuMonitorApplying$5,
	cpuNeedsDetection: cpuNeedsDetection$5,
	cpuNow: cpuNow$5,
	cpuOcTitle: cpuOcTitle$5,
	cpuOnBoot: cpuOnBoot$5,
	cpuOperationFailed: cpuOperationFailed$5,
	cpuPleaseWait: cpuPleaseWait$5,
	cpuPresetBoardAverage: cpuPresetBoardAverage$5,
	cpuPresetMidPoint: cpuPresetMidPoint$5,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$5,
	cpuScale: cpuScale$5,
	cpuServiceAction: cpuServiceAction$5,
	cpuServiceFailed: cpuServiceFailed$5,
	cpuStatusUnavailable: cpuStatusUnavailable$5,
	cpuTarget: cpuTarget$5,
	cpuTemperature: cpuTemperature$5,
	cpuThermalLimit: cpuThermalLimit$5,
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
	cuKernelAction: cuKernelAction$5,
	cuKernelFailed: cuKernelFailed$5,
	cuKernelManaged: cuKernelManaged$5,
	cuOperationFailed: cuOperationFailed$5,
	current: current$5,
	desktopCode: desktopCode$5,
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
	exitStatus: exitStatus$5,
	external: external$5,
	fan: fan$5,
	fanBalanced: fanBalanced$5,
	fanBoost: fanBoost$5,
	fanCause: fanCause$5,
	fanCurvePoints: fanCurvePoints$5,
	fanDeckyOverride: fanDeckyOverride$5,
	fanDesktopControl: fanDesktopControl$5,
	fanDesktopOverride: fanDesktopOverride$5,
	fanDesktopPresets: fanDesktopPresets$5,
	fanExternalAction: fanExternalAction$5,
	fanExternalFailed: fanExternalFailed$5,
	fanGuidance: fanGuidance$5,
	fanHottest: fanHottest$5,
	fanLivePresets: fanLivePresets$5,
	fanManualControl: fanManualControl$5,
	fanManualShort: fanManualShort$5,
	fanModeCurve: fanModeCurve$5,
	fanModeFirmware: fanModeFirmware$5,
	fanModeFixed: fanModeFixed$5,
	fanModeMix: fanModeMix$5,
	fanOperationFailed: fanOperationFailed$5,
	fanOverview: fanOverview$5,
	fanPresets: fanPresets$5,
	fanPresetsHint: fanPresetsHint$5,
	fanPump: fanPump$5,
	fanPumpFloor: fanPumpFloor$5,
	fanPwmChannel: fanPwmChannel$5,
	fanQuiet: fanQuiet$5,
	fanResume: fanResume$5,
	fanRpmObserved: fanRpmObserved$5,
	fanServiceDrives: fanServiceDrives$5,
	fanSharedFloor: fanSharedFloor$5,
	fanStopped: fanStopped$5,
	fanUnverified: fanUnverified$5,
	fanWiring: fanWiring$5,
	fans: fans$5,
	gameCommunity: gameCommunity$5,
	gameCpuNote: gameCpuNote$5,
	gameCurrent: gameCurrent$5,
	gameNoProfile: gameNoProfile$5,
	gameNotRunning: gameNotRunning$5,
	gameProfileActive: gameProfileActive$5,
	gameProfileApplied: gameProfileApplied$5,
	gameProfileNotApplied: gameProfileNotApplied$5,
	gameProfileRestored: gameProfileRestored$5,
	gameProfileSave: gameProfileSave$5,
	gameProfilesAction: gameProfilesAction$5,
	gameProfilesFailed: gameProfilesFailed$5,
	gameSavedShort: gameSavedShort$5,
	gamesEmpty: gamesEmpty$5,
	gddr6Action: gddr6Action$5,
	gddr6Failed: gddr6Failed$5,
	gddr6LiveButton: gddr6LiveButton$5,
	gddr6LiveLeft: gddr6LiveLeft$5,
	gddr6Monitoring: gddr6Monitoring$5,
	gddr6MonitoringHint: gddr6MonitoringHint$5,
	gddr6Off: gddr6Off$5,
	gddr6PatchButton: gddr6PatchButton$5,
	gddr6PatchConfirm: gddr6PatchConfirm$5,
	gddr6PatchInactive: gddr6PatchInactive$5,
	gddr6PatchOk: gddr6PatchOk$5,
	gddr6PatchTitle: gddr6PatchTitle$5,
	gddr6Patching: gddr6Patching$5,
	gddr6Unavailable: gddr6Unavailable$5,
	governor: governor$5,
	governorConflict: governorConflict$5,
	governorMissing: governorMissing$5,
	governorService: governorService$5,
	governorStopped: governorStopped$5,
	governorUnresponsive: governorUnresponsive$5,
	gpuAction: gpuAction$5,
	gpuActiveRange: gpuActiveRange$5,
	gpuBusyCause: gpuBusyCause$5,
	gpuBusyFailed: gpuBusyFailed$5,
	gpuBusyGuidance: gpuBusyGuidance$5,
	gpuCause: gpuCause$5,
	gpuConflictFailed: gpuConflictFailed$5,
	gpuDbusAction: gpuDbusAction$5,
	gpuDbusCause: gpuDbusCause$5,
	gpuDbusFailed: gpuDbusFailed$5,
	gpuDetails: gpuDetails$5,
	gpuFabricClock: gpuFabricClock$5,
	gpuLive: gpuLive$5,
	gpuMemoryClock: gpuMemoryClock$5,
	gpuOperationFailed: gpuOperationFailed$5,
	gpuRangeAction: gpuRangeAction$5,
	gpuRangeCause: gpuRangeCause$5,
	gpuRangeFailed: gpuRangeFailed$5,
	gpuResets: gpuResets$5,
	gpuResetsHint: gpuResetsHint$5,
	gpuResetsNone: gpuResetsNone$5,
	gpuServiceAction: gpuServiceAction$5,
	gpuServiceFailed: gpuServiceFailed$5,
	gpuSocClock: gpuSocClock$5,
	gpuValidatedRange: gpuValidatedRange$5,
	gpuVerifyFailed: gpuVerifyFailed$5,
	gpuVoltage: gpuVoltage$5,
	gpuVoltageFailed: gpuVoltageFailed$5,
	hardwareAction: hardwareAction$5,
	hardwareFailed: hardwareFailed$5,
	helperAction: helperAction$5,
	helperCause: helperCause$5,
	helperFailed: helperFailed$5,
	hide: hide$5,
	highFrequencyCyanOnly: highFrequencyCyanOnly$5,
	highFrequencyPoints: highFrequencyPoints$5,
	highFrequencyPointsHint: highFrequencyPointsHint$5,
	inputVoltage: inputVoltage$5,
	install: install$5,
	installExactProfile: installExactProfile$5,
	internalAction: internalAction$5,
	internalFailed: internalFailed$5,
	keep: keep$5,
	language: language$5,
	launchCoach: launchCoach$5,
	launchCoachHint: launchCoachHint$5,
	launchCoachNeedsProton: launchCoachNeedsProton$5,
	launchCoachNext: launchCoachNext$5,
	layoutGrid: layoutGrid$5,
	layoutList: layoutList$5,
	likelyCause: likelyCause$5,
	liveRoutingUnchanged: liveRoutingUnchanged$5,
	loadingCpu: loadingCpu$5,
	loadingGpu: loadingGpu$5,
	loadingTopology: loadingTopology$5,
	manualApplyWarning: manualApplyWarning$5,
	memory: memory$5,
	memoryAllocation: memoryAllocation$5,
	memoryAndVideo: memoryAndVideo$5,
	memoryBackingSwap: memoryBackingSwap$5,
	memoryFree: memoryFree$5,
	memoryMonitoring: memoryMonitoring$5,
	memoryVideo: memoryVideo$5,
	mode: mode$5,
	monitoring: monitoring$5,
	more: more$5,
	next: next$5,
	no: no$5,
	noResponseAction: noResponseAction$5,
	noResponseFailed: noResponseFailed$5,
	oberonBusy: oberonBusy$5,
	oberonIdle: oberonIdle$5,
	oberonReady: oberonReady$5,
	operationInProgress: operationInProgress$5,
	panelAppearance: panelAppearance$5,
	panelBack: panelBack$5,
	panelDefaultMonitor: panelDefaultMonitor$5,
	panelEntryView: panelEntryView$5,
	panelHome: panelHome$5,
	panelLastView: panelLastView$5,
	panelMemoryTimeout: panelMemoryTimeout$5,
	panelMinutesLeft: panelMinutesLeft$5,
	panelQuick: panelQuick$5,
	panelResetAppearance: panelResetAppearance$5,
	panelSelected: panelSelected$5,
	panelSensorGroup: panelSensorGroup$5,
	pending: pending$5,
	perGameProfiles: perGameProfiles$5,
	persistent: persistent$5,
	personalization: personalization$5,
	power: power$5,
	privilegeAction: privilegeAction$5,
	privilegeFailed: privilegeFailed$5,
	profileBalanced: profileBalanced$5,
	profileBenchmark: profileBenchmark$5,
	profileGaming: profileGaming$5,
	profileRecovery: profileRecovery$5,
	protocolAction: protocolAction$5,
	protocolCause: protocolCause$5,
	protocolFailed: protocolFailed$5,
	pythonAction: pythonAction$5,
	ramTotal: ramTotal$5,
	ramUsed: ramUsed$5,
	readOnly: readOnly$5,
	refreshInterval: refreshInterval$5,
	refreshIntervalHint: refreshIntervalHint$5,
	remove: remove$5,
	removeGame: removeGame$5,
	reportRecorded: reportRecorded$5,
	reportTarget: reportTarget$5,
	reportsClear: reportsClear$5,
	reportsEmpty: reportsEmpty$5,
	reportsSend: reportsSend$5,
	reportsSendAll: reportsSendAll$5,
	reportsSent: reportsSent$5,
	reportsTab: reportsTab$5,
	requestAction: requestAction$5,
	requestFailed: requestFailed$5,
	restartService: restartService$5,
	restore: restore$5,
	retryGuidance: retryGuidance$5,
	runAutomaticFirst: runAutomaticFirst$5,
	safeCuMinimum: safeCuMinimum$5,
	safeRange: safeRange$5,
	save: save$5,
	savedGames: savedGames$5,
	sensorInventory: sensorInventory$5,
	sensorLayout: sensorLayout$5,
	sensorReading: sensorReading$5,
	serviceNotInstalled: serviceNotInstalled$5,
	serviceRemovedBootProfile: serviceRemovedBootProfile$5,
	serviceRunningBoot: serviceRunningBoot$5,
	serviceRunningNoBoot: serviceRunningNoBoot$5,
	serviceStarting: serviceStarting$5,
	serviceStopped: serviceStopped$5,
	serviceStoppedBoot: serviceStoppedBoot$5,
	settingsTab: settingsTab$5,
	sleepActions: sleepActions$5,
	sleepDescPause: sleepDescPause$5,
	sleepDescS3: sleepDescS3$5,
	sleepDescS4: sleepDescS4$5,
	sleepDiskDesc: sleepDiskDesc$5,
	sleepDiskPlatform: sleepDiskPlatform$5,
	sleepDiskShutdown: sleepDiskShutdown$5,
	sleepDiskStorage: sleepDiskStorage$5,
	sleepEightCores: sleepEightCores$5,
	sleepHibernateDisk: sleepHibernateDisk$5,
	sleepHibernateNow: sleepHibernateNow$5,
	sleepHibernateStatus: sleepHibernateStatus$5,
	sleepInstallHint: sleepInstallHint$5,
	sleepInstant: sleepInstant$5,
	sleepLoading: sleepLoading$5,
	sleepMode: sleepMode$5,
	sleepModePause: sleepModePause$5,
	sleepModeS3: sleepModeS3$5,
	sleepModeS4: sleepModeS4$5,
	sleepModule: sleepModule$5,
	sleepNotInstalled: sleepNotInstalled$5,
	sleepNow: sleepNow$5,
	sleepOff: sleepOff$5,
	sleepPauseNow: sleepPauseNow$5,
	sleepPowerOff: sleepPowerOff$5,
	sleepReady: sleepReady$5,
	sleepRefresh: sleepRefresh$5,
	sleepResumeNow: sleepResumeNow$5,
	sleepShutdownDefault: sleepShutdownDefault$5,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$5,
	sleepShutdownWake: sleepShutdownWake$5,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$5,
	sleepStatus: sleepStatus$5,
	sleepTab: sleepTab$5,
	sleepThreads: sleepThreads$5,
	sleepTitle: sleepTitle$5,
	sleepUnlockedWarn: sleepUnlockedWarn$5,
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
	ttmAction: ttmAction$5,
	ttmApply: ttmApply$5,
	ttmApplyDescription: ttmApplyDescription$5,
	ttmCause: ttmCause$5,
	ttmFailed: ttmFailed$5,
	ttmGttOverride: ttmGttOverride$5,
	ttmHelp: ttmHelp$5,
	ttmKernelDefault: ttmKernelDefault$5,
	ttmLegacy: ttmLegacy$5,
	ttmLimit: ttmLimit$5,
	ttmNextBoot: ttmNextBoot$5,
	ttmNow: ttmNow$5,
	ttmReading: ttmReading$5,
	ttmSetElsewhere: ttmSetElsewhere$5,
	ttmSetElsewhereShort: ttmSetElsewhereShort$5,
	ttmTitle: ttmTitle$5,
	ttmUnavailable: ttmUnavailable$5,
	ttmVramPending: ttmVramPending$5,
	unavailable: unavailable$5,
	unchanged: unchanged$5,
	unknownCause: unknownCause$5,
	unlockFrequencies: unlockFrequencies$5,
	usage: usage$5,
	voltageApplyPoints: voltageApplyPoints$5,
	voltageConfirm: voltageConfirm$5,
	voltageCustom: voltageCustom$5,
	voltageDiscard: voltageDiscard$5,
	voltageGovernor: voltageGovernor$5,
	voltageHint: voltageHint$5,
	voltageLab: voltageLab$5,
	voltageNeedsCyan: voltageNeedsCyan$5,
	vramAction: vramAction$5,
	vramApply: vramApply$5,
	vramApplyDescription: vramApplyDescription$5,
	vramCurrentSize: vramCurrentSize$5,
	vramFailed: vramFailed$5,
	vramPartition: vramPartition$5,
	vramPending: vramPending$5,
	vramRebootRequired: vramRebootRequired$5,
	vramTtmConflict: vramTtmConflict$5,
	vramUnavailable: vramUnavailable$5,
	vrmUnavailable: vrmUnavailable$5,
	waitingForSample: waitingForSample$5,
	yes: yes$5
};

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
var backendFailed$4 = "El backend del plugin tuvo un error inesperado.";
var board$4 = "Placa";
var boardSetup$4 = "Configuración de placa";
var bootAfterRestart$4 = "Se aplica después de reiniciar.";
var bootCh7218Fix$4 = "Corrección de pantalla negra en CH7218";
var bootCh7218Vrr$4 = "Forzar VRR en CH7218";
var bootCuWarning$4 = "Desactiva el servicio CU Live Manager antes de habilitar esta opción. Úsala solo si tu placa es estable con 40 unidades de cómputo.";
var bootDisableHdmi21$4 = "Desactivar HDMI 2.1 y DSC";
var bootDisableMitigations$4 = "Desactivar mitigaciones de seguridad de la CPU";
var bootDisableRelink$4 = "Desactivar recuperación de imagen";
var bootDisableSmt$4 = "Desactivar SMT";
var bootDistro$4 = "Distribución";
var bootDynamicUma$4 = "UMA dinámica";
var bootDynamicUmaOptout$4 = "Desactivar parche UMA dinámica 512 MiB";
var bootExternal$4 = "Configurado fuera de Control Center";
var bootForceDsc$4 = "Forzar DSC en VMM7100";
var bootGddr6$4 = "Cargar el sensor GDDR6 al arrancar";
var bootGddr6Warning$4 = "El sensor GDDR6 comparte el buzón del SMU con Cyan cuando el gobernador usa el modo SMU.";
var bootHdr10$4 = "Carga fija HDR10+ (experimental)";
var bootHdrFormat$4 = "54 dígitos hexadecimales que empiezan por 8b8490.";
var bootIntelIommu$4 = "Parámetro Intel IOMMU (Anti-cheat / EAC)";
var bootIntelIommuWarning$4 = "Configura intel_iommu=on en la línea de comandos del kernel. El hardware AMD ignora este parámetro, pero Easy Anti-Cheat (como Fortnite) exige que esté presente al iniciar. El cambio se aplica después de reiniciar y se puede restaurar desde Control Center.";
var bootInvalidValue$4 = "Revisa el formato del parámetro.";
var bootIommu$4 = "Modo IOMMU estricto (Anti-cheat / EAC)";
var bootIommuWarning$4 = "Configura iommu.passthrough=0 en la línea de comandos del kernel, requerido por Easy Anti-Cheat (como Fortnite) en Linux. Asegúrate de tener instalado el ajuste IOMMU de GPU de Ciphay para que la GPU de la BC-250 siga en modo identity. El cambio se aplica después de reiniciar y se puede restaurar desde Control Center.";
var bootIsUnsupported$4 = "No disponible en el kernel actual";
var bootKexec$4 = "Desactivar kexec al arrancar (Anti-cheat / EAC)";
var bootKexecWarning$4 = "Establece sysctl.kernel.kexec_load_disabled=1 en la línea de comandos del kernel para que el kernel en ejecución no pueda reemplazarse mediante kexec. Requerido por Easy Anti-Cheat (como Fortnite) en Linux. El cambio se aplica tras reiniciar y puede restaurarse desde Control Center.";
var bootLoader$4 = "Cargador de arranque";
var bootLoading$4 = "Comprobando parámetros de arranque…";
var bootLockdown$4 = "Bloqueo del kernel · integrity (Anti-cheat / EAC)";
var bootLockdownWarning$4 = "Configura lockdown=integrity en la línea de comandos del kernel para bloquear modificaciones del kernel sin firmar, requerido por Easy Anti-Cheat (como Fortnite) en Linux. Nota: mientras esté activo, las escrituras directas con flashrom quedan bloqueadas hasta que lo desactives. El cambio se aplica después de reiniciar y se puede restaurar desde Control Center.";
var bootLsm$4 = "Pila BPF LSM (Ubuntu 26.04 o anterior · EAC)";
var bootLsmWarning$4 = "Configura lsm=landlock,lockdown,yama,integrity,apparmor,bpf en la línea de comandos del kernel. Easy Anti-Cheat Linux v2 lo requiere en Ubuntu 26.04 o anterior junto con lockdown=integrity, iommu.passthrough=0 y sysctl.kernel.kexec_load_disabled=1. El cambio se aplica después de reiniciar y se puede restaurar desde Control Center.";
var bootMastag$4 = "Opciones del kernel de MastaG";
var bootMitigationsWarning$4 = "Desactivar las mitigaciones reduce la protección contra vulnerabilidades del procesador.";
var bootMuteMessages$4 = "Ocultar mensajes de arranque";
var bootNonHws$4 = "Usar el planificador de GPU non-HWS";
var bootNvmePollQueues$4 = "Colas de sondeo NVMe (suspensión S3)";
var bootParameters$4 = "Parámetros de arranque";
var bootPendingRestart$4 = "Pendiente de reinicio";
var bootRecheck$4 = "Actualizar parámetros de arranque";
var bootRelink$4 = "Recuperar imagen al arrancar";
var bootRestoreDefault$4 = "Restaurar valor predeterminado";
var bootSmtLive$4 = "SMT ahora (sesión actual)";
var bootSmtLiveNote$4 = "Cambia el multihilo simultáneo al instante sin reiniciar; vuelve al ajuste de arranque en el próximo inicio.";
var bootSmuGuard$4 = "Proteger el SMU al arrancar";
var bootUnlockCu$4 = "Desbloquear 40 unidades de cómputo";
var bootUnsupported$4 = "Esta configuración de arranque no es compatible aquí. Consulta los parámetros de arranque en Escritorio.";
var bootWgpFormat$4 = "Cuatro máscaras hexadecimales, p. ej. 0x1,0x1,0x1,0x1.";
var bootWgpMask$4 = "Máscara selectiva de CU";
var busyAction$4 = "Espera a que termine la operación, actualiza y vuelve a intentarlo una vez.";
var busyCause$4 = "Una acción anterior, un flujo de Escritorio o un toolkit externo mantiene ocupado el hardware.";
var busyFailed$4 = "Todavía hay otra operación de BC250 en ejecución.";
var cancel$4 = "Cancelar";
var channel$4 = "Canal PWM";
var close$4 = "Cerrar";
var communityAppliedAll$4 = "Configuración comunitaria aplicada para {game}.";
var communityAppliedLaunch$4 = "Opciones de lanzamiento actualizadas en Steam para este juego.";
var communityAppliedProton$4 = "Versión de Proton establecida en {tool}.";
var communityAppliedRadv$4 = "Override RADV (~/.drirc) activo";
var communityApplyAll$4 = "Aplicar fix";
var communityApplyLaunch$4 = "Aplicar opciones";
var communityApplyProton$4 = "Usar Proton";
var communityBackToList$4 = "Ver juegos";
var communityFrameGen$4 = "Frame Gen";
var communityFrameGenOn$4 = "Activada";
var communityMastagHint$4 = "Proton MastaG aplica los ajustes coincidentes automáticamente al iniciar el juego.";
var communityMastagTitle$4 = "Preset de Proton MastaG";
var communityModeAll$4 = "Todo";
var communityModeAuto$4 = "Auto";
var communityModeMatching$4 = "Coinc.";
var communityModeOff$4 = "Off";
var communityNoCompatibleInstalled$4 = "Ningún juego instalado coincide aún con los catálogos.";
var communityOverlayChoice$4 = "Conservar selección de la superposición";
var communityPresets$4 = "Presets comunitarios";
var communityPresetsEmpty$4 = "No se encontraron presets comunitarios para este juego.";
var communityPresetsNotLoaded$4 = "Catálogos sin descargar. Actualiza para comprobar presets de MastaG y de la comunidad.";
var communityPresetsPartial$4 = "No se pudo actualizar: {sources}. Se conservan los datos en caché.";
var communityPresetsRefresh$4 = "Actualizar catálogos";
var communityPresetsRefreshing$4 = "Actualizando…";
var communityPresetsUpdated$4 = "Catálogos actualizados.";
var communityRestore$4 = "Restaurar";
var communityRestored$4 = "Se limpiaron las correcciones comunitarias de este juego.";
var communitySelectInstalled$4 = "Juegos instalados compatibles";
var communitySteamApiUnavailable$4 = "La API de Steam no está disponible aquí. Regla RADV guardada; aplica las opciones de Steam desde Modo Escritorio.";
var communityUpscaler$4 = "Escalador";
var compatApply$4 = "Aplicar compatibilidad";
var compatConfirm$4 = "Cyan se reinicia para aplicarlo. Si respondía, se restaura tu rango de frecuencia actual.";
var compatFixFrequency$4 = "Corregir frecuencias";
var compatFixMetrics$4 = "Corregir métricas";
var compatHint$4 = "Tocalo sólo si las lecturas de arriba se ven mal.";
var compatNeedsCyan$4 = "Instala Cyan (o detén Oberon) desde Modo Escritorio para cambiar esto.";
var compatProcessWarning$4 = "La lectura process recorre cada archivo abierto de cada programa. Con un juego abierto, Cyan deja de responder: el rango, los puntos +2000 MHz y el laboratorio de voltaje no funcionan hasta que el juego se cierra. busy-flag es la opción predeterminada.";
var compatSetMethod$4 = "Método del governor";
var compatStaged$4 = "Cyan no está en ejecución: el cambio se guarda y Cyan se reinicia con él (si está habilitado) o lo usará en su próximo arranque.";
var compatTemperature$4 = "LECTURA DE TEMPERATURA";
var compatTitle$4 = "Compatibilidad";
var compatUsage$4 = "Lectura de uso";
var compute$4 = "COMPUTE UNITS";
var contextAction$4 = "Usa BC250 Control Center en Modo Escritorio en este sistema.";
var contextFailed$4 = "Este sistema no puede ejecutar Quick Access.";
var controller$4 = "Controlador";
var copied$4 = "Detalles copiados";
var copyDetails$4 = "Copiar detalles";
var copyFailed$4 = "Copiar no está disponible aquí";
var couchApply$4 = "Aplicar perfil";
var couchMemoryTitle$4 = "Perfiles de memoria de Couch 250";
var couchRestore$4 = "Restaurar ajustes previos";
var cpuApplyAuto$4 = "Aplicar OC · escala automática";
var cpuApplyManual$4 = "Aplicar OC · escala manual";
var cpuApplying$4 = "Aplicando overclock de CPU";
var cpuCause$4 = "El detector, la dependencia stress, el helper SMU o el perfil elegido no terminaron de forma segura.";
var cpuCoreLabel$4 = "Núcleo";
var cpuCoreLocked$4 = "Bloqueado";
var cpuCoresSummary$4 = "{active}/{total} núcleos · {threads} hilos";
var cpuDetectHelp$4 = "Calibra bajo carga y aplica el resultado exacto";
var cpuDetected$4 = "Configuración detectada";
var cpuEstimatedVid$4 = "VID estimado";
var cpuFrequency$4 = "Frecuencia objetivo";
var cpuGuidance$4 = "Revisa el perfil validado en Modo Escritorio.";
var cpuHelperUnavailable$4 = "El helper CPU protegido no está disponible.";
var cpuLiveClock$4 = "Frecuencia en vivo";
var cpuManual$4 = "Escala manual";
var cpuManualHelp$4 = "Requiere una detección automática de esta frecuencia";
var cpuModeBoot$4 = "Servicio de arranque";
var cpuMonitorApplying$4 = "Espera un momento: se está aplicando y probando el OC de CPU a {target} MHz. Vigila las temperaturas mientras dura.";
var cpuNeedsDetection$4 = "Ejecuta la detección temporal antes de aplicar o guardar un perfil.";
var cpuNow$4 = "Frecuencia actual";
var cpuOcTitle$4 = "Overclock";
var cpuOnBoot$4 = "Aplicado al arrancar";
var cpuOperationFailed$4 = "Falló la operación de CPU.";
var cpuPleaseWait$4 = "Espera un momento · la prueba está ejecutándose";
var cpuPresetBoardAverage$4 = "Placa promedio";
var cpuPresetMidPoint$4 = "Punto medio";
var cpuPresetSafeMaximum$4 = "Máximo seguro";
var cpuScale$4 = "Escala SMU";
var cpuServiceAction$4 = "Instálalo solo después de que el perfil exacto pase su prueba en vivo en este arranque.";
var cpuServiceFailed$4 = "El servicio de arranque de la CPU no cambió.";
var cpuStatusUnavailable$4 = "No se pudo leer el estado protegido de CPU.";
var cpuTarget$4 = "Objetivo";
var cpuTemperature$4 = "Temperatura";
var cpuThermalLimit$4 = "Límite térmico";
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
var cuKernelAction$4 = "Desactiva el desbloqueo de CU del kernel en Modo Escritorio para cambiar el enrutado aquí.";
var cuKernelFailed$4 = "El kernel gestiona las Compute Units.";
var cuKernelManaged$4 = "El kernel BC-250 gestiona las Compute Units (bc250_cc_write_mode=3) y las desbloqueó todas al arrancar. Esta pestaña es de solo lectura; desactiva el desbloqueo por kernel en Modo Escritorio para cambiar el enrutado.";
var cuOperationFailed$4 = "Falló la operación de CU.";
var current$4 = "ACTUAL";
var desktopCode$4 = "Código de escritorio";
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
var exitStatus$4 = "Estado de salida";
var external$4 = "La topología cambió fuera de Quick Access.";
var fan$4 = "VENTILADOR";
var fanBalanced$4 = "Equilibrado";
var fanBoost$4 = "Intenso";
var fanCause$4 = "El driver NCT, la ruta hwmon, el canal PWM o la verificación de escritura no están disponibles.";
var fanCurvePoints$4 = "Curva · {count} puntos";
var fanDeckyOverride$4 = "Control temporal de Decky";
var fanDesktopControl$4 = "Siguiendo al Escritorio";
var fanDesktopOverride$4 = "Cambio manual desde Escritorio";
var fanDesktopPresets$4 = "Perfiles de Escritorio";
var fanExternalAction$4 = "Primero recupera el control en la página Ventiladores del escritorio.";
var fanExternalFailed$4 = "El ventilador está cedido a otro programa.";
var fanGuidance$4 = "Devuelve el canal a Automático y vuelve a intentarlo.";
var fanHottest$4 = "Sensor más caliente";
var fanLivePresets$4 = "Perfiles temporales";
var fanManualControl$4 = "Control manual por PWM";
var fanManualShort$4 = "PWM manual";
var fanModeCurve$4 = "Curva";
var fanModeFirmware$4 = "BIOS";
var fanModeFixed$4 = "Fija";
var fanModeMix$4 = "Mezcla";
var fanOperationFailed$4 = "Falló la operación del ventilador.";
var fanOverview$4 = "Resumen";
var fanPresets$4 = "Preajustes";
var fanPresetsHint$4 = "Cada preajuste ajusta a la vez los ventiladores del sistema activos, nunca PWM2 ni un conector marcado como bomba. Las velocidades empiezan en 20 %.";
var fanPump$4 = "Bomba";
var fanPumpFloor$4 = "Este conector mueve una bomba: nunca baja del 30 %.";
var fanPwmChannel$4 = "Conectores de ventilador";
var fanQuiet$4 = "Silencio";
var fanResume$4 = "Reanudar servicio de ventiladores";
var fanRpmObserved$4 = "RPM observadas";
var fanServiceDrives$4 = "El servicio de ventiladores del escritorio controla este conector. Una velocidad que pongas aquí lo pausa hasta que lo reanudes.";
var fanSharedFloor$4 = "Decky aplica un mínimo del 20 % en los perfiles de velocidad fija.";
var fanStopped$4 = "Ventilador detenido";
var fanUnverified$4 = "cableado sin verificar";
var fanWiring$4 = "PWM 2 es el canal predeterminado; confirma el cableado de bomba/ventilador antes de aplicar una velocidad manual.";
var fans$4 = "Ventiladores";
var gameCommunity$4 = "Comunidad";
var gameCpuNote$4 = "La CPU mantiene su ajuste actual: su overclock solo es confiable tras una prueba de estrés, que no puede ejecutarse cada vez que abres un juego.";
var gameCurrent$4 = "En juego";
var gameNoProfile$4 = "Sin perfil: usa tu configuración actual";
var gameNotRunning$4 = "Abre un juego para asignarle su propio perfil de GPU y ventiladores.";
var gameProfileActive$4 = "ACTIVO";
var gameProfileApplied$4 = "Perfil del juego aplicado";
var gameProfileNotApplied$4 = "No se aplicó el perfil del juego";
var gameProfileRestored$4 = "Se restauró tu configuración anterior";
var gameProfileSave$4 = "Guardar para este juego";
var gameProfilesAction$4 = "Quita un juego que ya no uses y vuelve a guardar.";
var gameProfilesFailed$4 = "No se guardó el perfil por juego.";
var gameSavedShort$4 = "Guardados";
var gamesEmpty$4 = "Aún no hay juegos guardados.";
var gddr6Action$4 = "Necesita firmware P3.0 y un gobernador de GPU que ya haya terminado de arrancar.";
var gddr6Failed$4 = "No se aplicó el parche de temperatura GDDR6.";
var gddr6LiveButton$4 = "Monitorizar en vivo";
var gddr6LiveLeft$4 = "En vivo · quedan {minutes} min";
var gddr6Monitoring$4 = "Monitoreo de GDDR6";
var gddr6MonitoringHint$4 = "Lee la temperatura de cada chip de memoria a través de la SMU mientras esté encendido, 10 minutos como máximo; luego se apaga solo, como en la app de escritorio. La SMU la comparten el governor de GPU y el OC de CPU.";
var gddr6Off$4 = "Monitoreo apagado";
var gddr6PatchButton$4 = "Aplicar parche GDDR6 (este arranque)";
var gddr6PatchConfirm$4 = "Escribe en la SMU el parche revisado de bc250-memory-temperature para poder leer las temperaturas de la memoria, hasta el próximo reinicio. Es ingeniería inversa y, según su propio autor, no está totalmente verificado: un estado incorrecto podría alterar el tráfico de la GDDR6 y causar inestabilidad o un cuelgue. Solo para firmware P3.0; espera si el governor de GPU está arrancando.";
var gddr6PatchInactive$4 = "El parche GDDR6 no está aplicado en este arranque.";
var gddr6PatchOk$4 = "Aplicar parche";
var gddr6PatchTitle$4 = "¿Aplicar el parche de temperatura GDDR6?";
var gddr6Patching$4 = "Aplicando el parche GDDR6…";
var gddr6Unavailable$4 = "No detectado · aplica primero el parche SMU desde el modo Escritorio.";
var governor$4 = "Gobernador";
var governorConflict$4 = "Cyan y Oberon están activos. Detén uno desde Modo Escritorio.";
var governorMissing$4 = "Activa Cyan u Oberon desde Modo Escritorio.";
var governorService$4 = "Servicio del gobernador";
var governorStopped$4 = "El servicio del governor no está en ejecución. Usa Activar servicio abajo.";
var governorUnresponsive$4 = "Cyan no responde (la lectura de uso \"process\" lo bloquea con un juego abierto). Los controles de rango fallarán hasta que responda; cambia Lectura de uso a busy-flag.";
var gpuAction$4 = "Actualiza el estado de GPU y verifica el governor activo en Modo Escritorio.";
var gpuActiveRange$4 = "Rango activo";
var gpuBusyCause$4 = "La GPU no está en el estado de reposo requerido para este cambio de Oberon.";
var gpuBusyFailed$4 = "La GPU no está en reposo.";
var gpuBusyGuidance$4 = "Espera a que la GPU vuelva a 1000 MHz y reintenta.";
var gpuCause$4 = "El governor activo o el estado vivo del hardware no verificó el cambio solicitado.";
var gpuConflictFailed$4 = "Cyan y Oberon están activos a la vez.";
var gpuDbusAction$4 = "En Modo Escritorio deja un solo governor activo y espera a que D-Bus indique Conectado.";
var gpuDbusCause$4 = "Cyan está detenido, iniciando, mal configurado o en conflicto con Oberon.";
var gpuDbusFailed$4 = "Los controles del governor de GPU todavía no están listos.";
var gpuDetails$4 = "Detalles";
var gpuFabricClock$4 = "Reloj de fabric";
var gpuLive$4 = "GPU en vivo";
var gpuMemoryClock$4 = "Reloj de memoria";
var gpuOperationFailed$4 = "Falló la operación de GPU.";
var gpuRangeAction$4 = "Actualiza y elige uno de los perfiles o puntos seguros de GPU mostrados.";
var gpuRangeCause$4 = "El punto solicitado queda fuera de la tabla segura informada por el governor activo.";
var gpuRangeFailed$4 = "El rango de GPU seleccionado no es compatible ahora.";
var gpuResets$4 = "Reinicios de GPU";
var gpuResetsHint$4 = "El registro del kernel muestra que la GPU se colgó desde que arrancó el equipo. Los detalles están en GPU › Detalles.";
var gpuResetsNone$4 = "Ninguno desde el arranque";
var gpuServiceAction$4 = "En Modo Escritorio, deja un solo gobernador activado y revisa el estado de su servicio.";
var gpuServiceFailed$4 = "El servicio del gobernador de GPU no cambió.";
var gpuSocClock$4 = "Reloj del SoC";
var gpuValidatedRange$4 = "Rango validado";
var gpuVerifyFailed$4 = "La GPU no confirmó el cambio.";
var gpuVoltage$4 = "Voltaje";
var gpuVoltageFailed$4 = "La curva de voltaje de la GPU no se cambió.";
var hardwareAction$4 = "Reinicia con el kernel BC250 y comprueba que la GPU (1002:13fe) aparece.";
var hardwareFailed$4 = "No se detectó el hardware BC-250.";
var helperAction$4 = "Reinstala BC250 Control Center desde Modo Escritorio y repara Quick Access.";
var helperCause$4 = "El helper no existe, no pertenece a root o puede ser modificado por otro usuario.";
var helperFailed$4 = "El helper protegido de BC250 falta o no es seguro.";
var hide$4 = "Ocultar detalles";
var highFrequencyCyanOnly$4 = "Disponible solo con el gobernador Cyan activo.";
var highFrequencyPoints$4 = "Puntos TOML por encima de 2000 MHz";
var highFrequencyPointsHint$4 = "Experimental. No garantiza estabilidad y puede colgar la pantalla o el sistema. Esto solo edita el archivo TOML; no cambia el rango de GPU en vivo.";
var inputVoltage$4 = "Entrada";
var install$4 = "Instalar servicio";
var installExactProfile$4 = "Se instalará exactamente el perfil aplicado y verificado en este arranque.";
var internalAction$4 = "Inténtalo una vez más; si se repite, copia los detalles para soporte.";
var internalFailed$4 = "El helper se detuvo de forma inesperada.";
var keep$4 = "Conservar objetivo";
var language$4 = "Idioma";
var launchCoach$4 = "Asistente de primer arranque";
var launchCoachHint$4 = "Ofrece configurar un juego compatible la primera vez que lo inicias.";
var launchCoachNeedsProton$4 = "Elige un Proton de MastaG instalado para usar estas opciones gráficas.";
var launchCoachNext$4 = "Los ajustes guardados se aplican la próxima vez que inicies el juego.";
var layoutGrid$4 = "Cuadrícula";
var layoutList$4 = "Lista";
var likelyCause$4 = "Causa probable";
var liveRoutingUnchanged$4 = "El ruteo vivo no cambiará.";
var loadingCpu$4 = "Leyendo helper y telemetría de CPU…";
var loadingGpu$4 = "Leyendo estado de la GPU…";
var loadingTopology$4 = "Leyendo topología WGP…";
var manualApplyWarning$4 = "Se prueba con estrés como en escritorio: pasos de 100 MHz hasta la frecuencia detectada con esta escala fija (1–2 min aprox.). Si un paso falla, se restaura el perfil detectado. Vigila la temperatura antes de instalar el servicio.";
var memory$4 = "MEMORIA";
var memoryAllocation$4 = "Asignación";
var memoryAndVideo$4 = "Memoria y video";
var memoryBackingSwap$4 = "Swap en disco";
var memoryFree$4 = "Disponible";
var memoryMonitoring$4 = "Monitoreo de memoria";
var memoryVideo$4 = "Gráficos";
var mode$4 = "Modo";
var monitoring$4 = "Monitorización";
var more$4 = "Más frecuencias";
var next$4 = "Siguiente paso";
var no$4 = "No";
var noResponseAction$4 = "Cierra y vuelve a abrir Quick Access; si se repite, reinicia Decky Loader.";
var noResponseFailed$4 = "El backend del plugin no respondió.";
var oberonBusy$4 = "Espera a que la GPU vuelva a 1000 MHz";
var oberonIdle$4 = "Cambios solo en reposo";
var oberonReady$4 = "Listo para cambiar";
var operationInProgress$4 = "Hay una operación en curso; el estado de GPU/CU se retoma cuando termine.";
var panelAppearance$4 = "Apariencia";
var panelBack$4 = "Volver";
var panelDefaultMonitor$4 = "Grupo de sensores inicial";
var panelEntryView$4 = "Abrir el acceso rápido en";
var panelHome$4 = "Menú principal";
var panelLastView$4 = "Última sección";
var panelMemoryTimeout$4 = "Duración de la lectura GDDR6";
var panelMinutesLeft$4 = "Quedan {minutes} min";
var panelQuick$4 = "Acceso rápido";
var panelResetAppearance$4 = "Restablecer apariencia";
var panelSelected$4 = "Seleccionado";
var panelSensorGroup$4 = "Grupo de sensores";
var pending$4 = "pendiente";
var perGameProfiles$4 = "Perfiles por juego";
var persistent$4 = "Persistente";
var personalization$4 = "Personalización";
var power$4 = "ENERGÍA";
var privilegeAction$4 = "Reinicia Decky Loader; si se repite, reinstala Quick Access desde Modo Escritorio.";
var privilegeFailed$4 = "Quick Access no se está ejecutando con permisos de root.";
var profileBalanced$4 = "Equilibrado";
var profileBenchmark$4 = "Benchmark";
var profileGaming$4 = "Juegos";
var profileRecovery$4 = "Recuperación";
var protocolAction$4 = "Repara Quick Access en Modo Escritorio y reinicia Decky Loader.";
var protocolCause$4 = "Solo se actualizó una parte de BC250 Control Center o Decky mantuvo un proceso antiguo del plugin.";
var protocolFailed$4 = "Quick Access y su helper tienen versiones diferentes.";
var pythonAction$4 = "El helper necesita Python 3.11 o posterior; actualiza el sistema y reinstala desde Modo Escritorio.";
var ramTotal$4 = "RAM total";
var ramUsed$4 = "RAM usada";
var readOnly$4 = "solo lectura";
var refreshInterval$4 = "Intervalo de actualización";
var refreshIntervalHint$4 = "Controla cada cuánto se actualizan la pestaña Monitorización y los sensores GDDR6. No afecta la velocidad al aplicar un cambio.";
var remove$4 = "Eliminar servicio";
var removeGame$4 = "Quitar";
var reportRecorded$4 = "Registrado el";
var reportTarget$4 = "Acción / destino";
var reportsClear$4 = "Limpiar";
var reportsEmpty$4 = "No hay errores registrados.";
var reportsSend$4 = "Enviar reporte";
var reportsSendAll$4 = "Enviar todos";
var reportsSent$4 = "Reporte enviado: {id}";
var reportsTab$4 = "Reportes";
var requestAction$4 = "Cierra y vuelve a abrir Quick Access, y elige uno de los valores mostrados.";
var requestFailed$4 = "El panel pidió un valor que no se ofrece.";
var restartService$4 = "Reiniciar servicio";
var restore$4 = "Restaurar estado vivo";
var retryGuidance$4 = "Espera unos segundos y vuelve a intentarlo.";
var runAutomaticFirst$4 = "Ejecuta primero la escala automática";
var safeCuMinimum$4 = "Quick Access mantiene un mínimo seguro de 24 CU.";
var safeRange$4 = "rango validado";
var save$4 = "Guardar selección";
var savedGames$4 = "Juegos guardados";
var sensorInventory$4 = "Inventario de sensores del kernel";
var sensorLayout$4 = "Vista de sensores";
var sensorReading$4 = "Leyendo sensores…";
var serviceNotInstalled$4 = "No hay ningún servicio de gobernador instalado. Prepara uno desde Modo Escritorio.";
var serviceRemovedBootProfile$4 = "Se elimina el servicio; el perfil detectado se conserva durante este arranque.";
var serviceRunningBoot$4 = "En ejecución · inicia con el sistema";
var serviceRunningNoBoot$4 = "En ejecución · no inicia con el sistema";
var serviceStarting$4 = "Arrancando o fallando al arrancar · reintentando";
var serviceStopped$4 = "Detenido · desactivado al iniciar";
var serviceStoppedBoot$4 = "Detenido · activo al iniciar";
var settingsTab$4 = "Configuración";
var sleepActions$4 = "ACCIONES RÁPIDAS";
var sleepDescPause$4 = "Pausa rápida: congela el juego (SIGSTOP), silencia el audio, pone el televisor en espera y reduce la velocidad de los ventiladores (protección a 65 °C). Reanudación instantánea con todos los núcleos.";
var sleepDescS3$4 = "ACPI S3 (~10 W): se suspende en menos de 1 s y se reanuda en unos 6–15 s. Conserva el juego y la sesión.";
var sleepDescS4$4 = "Hibernación S4 (~5,5 W): guarda la RAM en disco y apaga el equipo. Conserva todos los núcleos desbloqueados.";
var sleepDiskDesc$4 = "Elige «Apagado» si el modo «Plataforma» de ACPI deja encendidos los ventiladores o los LED tras hibernar.";
var sleepDiskPlatform$4 = "Plataforma";
var sleepDiskShutdown$4 = "Apagado";
var sleepDiskStorage$4 = "En disco";
var sleepEightCores$4 = "8 núcleos";
var sleepHibernateDisk$4 = "APAGADO DE HIBERNACIÓN S4";
var sleepHibernateNow$4 = "Hibernar (S4)";
var sleepHibernateStatus$4 = "Hibernación S4";
var sleepInstallHint$4 = "Instálalo desde BC250 Control Center → Ajustes adicionales → Compatibilidad → Sistema.";
var sleepInstant$4 = "Instantánea";
var sleepLoading$4 = "Comprobando la suspensión…";
var sleepMode$4 = "MODO DEL BOTÓN SUSPENDER";
var sleepModePause$4 = "Pausa";
var sleepModeS3$4 = "S3";
var sleepModeS4$4 = "S4";
var sleepModule$4 = "Módulo bc250_pm";
var sleepNotInstalled$4 = "No hay ningún proveedor de suspensión instalado";
var sleepNow$4 = "Suspender";
var sleepOff$4 = "Inactivo";
var sleepPauseNow$4 = "Pausa rápida";
var sleepPowerOff$4 = "COMPORTAMIENTO AL APAGAR";
var sleepReady$4 = "Listo";
var sleepRefresh$4 = "Actualizar estado";
var sleepResumeNow$4 = "Reanudar pausa";
var sleepShutdownDefault$4 = "Normal";
var sleepShutdownDefaultDesc$4 = "Apagado S5 normal con GPE desactivado (evita encendidos espontáneos).";
var sleepShutdownWake$4 = "Activación por USB";
var sleepShutdownWakeDesc$4 = "Usa S4 con zram (~5 W). Puedes encender la placa con un mando con cable o un receptor de 2,4 GHz en un puerto azul USB 3.0.";
var sleepStatus$4 = "ESTADO DEL ARRANQUE";
var sleepTab$4 = "Suspensión";
var sleepThreads$4 = "Hilos de CPU";
var sleepTitle$4 = "SUSPENSIÓN NATIVA";
var sleepUnlockedWarn$4 = "Con 8 núcleos desbloqueados, S3 vuelve con 6 hasta el próximo reinicio. Usa S4 o Pausa rápida para mantener los 8.";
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
var ttmAction$4 = "Lee el motivo bajo Límite de memoria GPU y vuelve a intentar cuando el gestor de arranque o rpm-ostree esté libre.";
var ttmApply$4 = "Aplicar límite";
var ttmApplyDescription$4 = "Se guarda como argumento de arranque del kernel, el mismo que usa la aplicación de escritorio. En Bazzite, rpm-ostree crea un nuevo despliegue y puede tardar un minuto.";
var ttmCause$4 = "Este sistema no puede conservar el argumento de arranque, otra herramienta ya fijó el límite, o el gestor de arranque o rpm-ostree rechazó el cambio.";
var ttmFailed$4 = "No se pudo cambiar el límite de memoria GPU.";
var ttmGttOverride$4 = "amdgpu.gttsize={value} está fijado y anula este límite; quítalo primero.";
var ttmHelp$4 = "Cuánta memoria del sistema puede usar la GPU además de su VRAM (GTT). Los juegos que se quedan sin VRAM la usan.";
var ttmKernelDefault$4 = "Valor del kernel";
var ttmLegacy$4 = "Una versión anterior de Control Center vuelve a aplicar un límite en cada arranque; aplica o restaura una vez para pasarlo al argumento de arranque.";
var ttmLimit$4 = "Límite TTM";
var ttmNextBoot$4 = "Próximo arranque";
var ttmNow$4 = "GTT ahora";
var ttmReading$4 = "Leyendo el límite de memoria GPU…";
var ttmSetElsewhere$4 = "Este límite se fijó fuera de Control Center y se deja como está.";
var ttmSetElsewhereShort$4 = "fijado por otro";
var ttmTitle$4 = "LÍMITE DE MEMORIA GPU";
var ttmUnavailable$4 = "En este sistema no se puede fijar el límite de memoria GPU.";
var ttmVramPending$4 = "Hay un nuevo tamaño de VRAM pendiente: el próximo arranque tendrá {size} de memoria del sistema, así que no se ofrecen límites mayores.";
var unavailable$4 = "no disponible";
var unchanged$4 = "Sin cambios";
var unknownCause$4 = "Quick Access recibió un fallo que todavía no coincide con un componente conocido.";
var unlockFrequencies$4 = "Desbloquear frecuencias";
var usage$4 = "Uso";
var voltageApplyPoints$4 = "Aplicar puntos";
var voltageConfirm$4 = "El gobernador Cyan se reinicia para leer la nueva curva y luego se restaura tu rango de frecuencia actual. Prueba la estabilidad antes de confiar en ella.";
var voltageCustom$4 = "Personalizado";
var voltageDiscard$4 = "Descartar";
var voltageGovernor$4 = "Gobernador";
var voltageHint$4 = "Solo suma voltaje a los puntos desde 2000 MHz. Abajo puedes ajustar un punto en pasos de 5 mV; el valor del gobernador es el mínimo.";
var voltageLab$4 = "Laboratorio de voltaje";
var voltageNeedsCyan$4 = "Inicia el gobernador Cyan para cambiar su curva de voltaje.";
var vramAction$4 = "Elige uno de los tamaños ofrecidos; si se repite, aplícalo desde Modo Escritorio.";
var vramApply$4 = "Aplicar VRAM";
var vramApplyDescription$4 = "Escribe la asignación de VRAM directamente en la CMOS. La velocidad de reloj y los tiempos de memoria no se modifican.";
var vramCurrentSize$4 = "Tamaño actual";
var vramFailed$4 = "No se pudo cambiar el tamaño de VRAM.";
var vramPartition$4 = "PARTICIÓN DE VRAM";
var vramPending$4 = "Cambio pendiente";
var vramRebootRequired$4 = "Se aplica tras el próximo reinicio.";
var vramTtmConflict$4 = "El límite de memoria GPU fijado para el próximo arranque ({limit}) es mayor que los {size} de memoria del sistema que deja este tamaño de VRAM. Bájalo después.";
var vramUnavailable$4 = "La partición de VRAM no está disponible en este sistema.";
var vrmUnavailable$4 = "No detectado · revisa la guía del sensor de alimentación.";
var waitingForSample$4 = "Esperando una lectura";
var yes$4 = "Sí";
var es419 = {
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
	backendFailed: backendFailed$4,
	board: board$4,
	boardSetup: boardSetup$4,
	bootAfterRestart: bootAfterRestart$4,
	bootCh7218Fix: bootCh7218Fix$4,
	bootCh7218Vrr: bootCh7218Vrr$4,
	bootCuWarning: bootCuWarning$4,
	bootDisableHdmi21: bootDisableHdmi21$4,
	bootDisableMitigations: bootDisableMitigations$4,
	bootDisableRelink: bootDisableRelink$4,
	bootDisableSmt: bootDisableSmt$4,
	bootDistro: bootDistro$4,
	bootDynamicUma: bootDynamicUma$4,
	bootDynamicUmaOptout: bootDynamicUmaOptout$4,
	bootExternal: bootExternal$4,
	bootForceDsc: bootForceDsc$4,
	bootGddr6: bootGddr6$4,
	bootGddr6Warning: bootGddr6Warning$4,
	bootHdr10: bootHdr10$4,
	bootHdrFormat: bootHdrFormat$4,
	bootIntelIommu: bootIntelIommu$4,
	bootIntelIommuWarning: bootIntelIommuWarning$4,
	bootInvalidValue: bootInvalidValue$4,
	bootIommu: bootIommu$4,
	bootIommuWarning: bootIommuWarning$4,
	bootIsUnsupported: bootIsUnsupported$4,
	bootKexec: bootKexec$4,
	bootKexecWarning: bootKexecWarning$4,
	bootLoader: bootLoader$4,
	bootLoading: bootLoading$4,
	bootLockdown: bootLockdown$4,
	bootLockdownWarning: bootLockdownWarning$4,
	bootLsm: bootLsm$4,
	bootLsmWarning: bootLsmWarning$4,
	bootMastag: bootMastag$4,
	bootMitigationsWarning: bootMitigationsWarning$4,
	bootMuteMessages: bootMuteMessages$4,
	bootNonHws: bootNonHws$4,
	bootNvmePollQueues: bootNvmePollQueues$4,
	bootParameters: bootParameters$4,
	bootPendingRestart: bootPendingRestart$4,
	bootRecheck: bootRecheck$4,
	bootRelink: bootRelink$4,
	bootRestoreDefault: bootRestoreDefault$4,
	bootSmtLive: bootSmtLive$4,
	bootSmtLiveNote: bootSmtLiveNote$4,
	bootSmuGuard: bootSmuGuard$4,
	bootUnlockCu: bootUnlockCu$4,
	bootUnsupported: bootUnsupported$4,
	bootWgpFormat: bootWgpFormat$4,
	bootWgpMask: bootWgpMask$4,
	busyAction: busyAction$4,
	busyCause: busyCause$4,
	busyFailed: busyFailed$4,
	cancel: cancel$4,
	channel: channel$4,
	close: close$4,
	communityAppliedAll: communityAppliedAll$4,
	communityAppliedLaunch: communityAppliedLaunch$4,
	communityAppliedProton: communityAppliedProton$4,
	communityAppliedRadv: communityAppliedRadv$4,
	communityApplyAll: communityApplyAll$4,
	communityApplyLaunch: communityApplyLaunch$4,
	communityApplyProton: communityApplyProton$4,
	communityBackToList: communityBackToList$4,
	communityFrameGen: communityFrameGen$4,
	communityFrameGenOn: communityFrameGenOn$4,
	communityMastagHint: communityMastagHint$4,
	communityMastagTitle: communityMastagTitle$4,
	communityModeAll: communityModeAll$4,
	communityModeAuto: communityModeAuto$4,
	communityModeMatching: communityModeMatching$4,
	communityModeOff: communityModeOff$4,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled$4,
	communityOverlayChoice: communityOverlayChoice$4,
	communityPresets: communityPresets$4,
	communityPresetsEmpty: communityPresetsEmpty$4,
	communityPresetsNotLoaded: communityPresetsNotLoaded$4,
	communityPresetsPartial: communityPresetsPartial$4,
	communityPresetsRefresh: communityPresetsRefresh$4,
	communityPresetsRefreshing: communityPresetsRefreshing$4,
	communityPresetsUpdated: communityPresetsUpdated$4,
	communityRestore: communityRestore$4,
	communityRestored: communityRestored$4,
	communitySelectInstalled: communitySelectInstalled$4,
	communitySteamApiUnavailable: communitySteamApiUnavailable$4,
	communityUpscaler: communityUpscaler$4,
	compatApply: compatApply$4,
	compatConfirm: compatConfirm$4,
	compatFixFrequency: compatFixFrequency$4,
	compatFixMetrics: compatFixMetrics$4,
	compatHint: compatHint$4,
	compatNeedsCyan: compatNeedsCyan$4,
	compatProcessWarning: compatProcessWarning$4,
	compatSetMethod: compatSetMethod$4,
	compatStaged: compatStaged$4,
	compatTemperature: compatTemperature$4,
	compatTitle: compatTitle$4,
	compatUsage: compatUsage$4,
	compute: compute$4,
	contextAction: contextAction$4,
	contextFailed: contextFailed$4,
	controller: controller$4,
	copied: copied$4,
	copyDetails: copyDetails$4,
	copyFailed: copyFailed$4,
	couchApply: couchApply$4,
	couchMemoryTitle: couchMemoryTitle$4,
	couchRestore: couchRestore$4,
	cpuApplyAuto: cpuApplyAuto$4,
	cpuApplyManual: cpuApplyManual$4,
	cpuApplying: cpuApplying$4,
	cpuCause: cpuCause$4,
	cpuCoreLabel: cpuCoreLabel$4,
	cpuCoreLocked: cpuCoreLocked$4,
	cpuCoresSummary: cpuCoresSummary$4,
	cpuDetectHelp: cpuDetectHelp$4,
	cpuDetected: cpuDetected$4,
	cpuEstimatedVid: cpuEstimatedVid$4,
	cpuFrequency: cpuFrequency$4,
	cpuGuidance: cpuGuidance$4,
	cpuHelperUnavailable: cpuHelperUnavailable$4,
	cpuLiveClock: cpuLiveClock$4,
	cpuManual: cpuManual$4,
	cpuManualHelp: cpuManualHelp$4,
	cpuModeBoot: cpuModeBoot$4,
	cpuMonitorApplying: cpuMonitorApplying$4,
	cpuNeedsDetection: cpuNeedsDetection$4,
	cpuNow: cpuNow$4,
	cpuOcTitle: cpuOcTitle$4,
	cpuOnBoot: cpuOnBoot$4,
	cpuOperationFailed: cpuOperationFailed$4,
	cpuPleaseWait: cpuPleaseWait$4,
	cpuPresetBoardAverage: cpuPresetBoardAverage$4,
	cpuPresetMidPoint: cpuPresetMidPoint$4,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$4,
	cpuScale: cpuScale$4,
	cpuServiceAction: cpuServiceAction$4,
	cpuServiceFailed: cpuServiceFailed$4,
	cpuStatusUnavailable: cpuStatusUnavailable$4,
	cpuTarget: cpuTarget$4,
	cpuTemperature: cpuTemperature$4,
	cpuThermalLimit: cpuThermalLimit$4,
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
	cuKernelAction: cuKernelAction$4,
	cuKernelFailed: cuKernelFailed$4,
	cuKernelManaged: cuKernelManaged$4,
	cuOperationFailed: cuOperationFailed$4,
	current: current$4,
	desktopCode: desktopCode$4,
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
	exitStatus: exitStatus$4,
	external: external$4,
	fan: fan$4,
	fanBalanced: fanBalanced$4,
	fanBoost: fanBoost$4,
	fanCause: fanCause$4,
	fanCurvePoints: fanCurvePoints$4,
	fanDeckyOverride: fanDeckyOverride$4,
	fanDesktopControl: fanDesktopControl$4,
	fanDesktopOverride: fanDesktopOverride$4,
	fanDesktopPresets: fanDesktopPresets$4,
	fanExternalAction: fanExternalAction$4,
	fanExternalFailed: fanExternalFailed$4,
	fanGuidance: fanGuidance$4,
	fanHottest: fanHottest$4,
	fanLivePresets: fanLivePresets$4,
	fanManualControl: fanManualControl$4,
	fanManualShort: fanManualShort$4,
	fanModeCurve: fanModeCurve$4,
	fanModeFirmware: fanModeFirmware$4,
	fanModeFixed: fanModeFixed$4,
	fanModeMix: fanModeMix$4,
	fanOperationFailed: fanOperationFailed$4,
	fanOverview: fanOverview$4,
	fanPresets: fanPresets$4,
	fanPresetsHint: fanPresetsHint$4,
	fanPump: fanPump$4,
	fanPumpFloor: fanPumpFloor$4,
	fanPwmChannel: fanPwmChannel$4,
	fanQuiet: fanQuiet$4,
	fanResume: fanResume$4,
	fanRpmObserved: fanRpmObserved$4,
	fanServiceDrives: fanServiceDrives$4,
	fanSharedFloor: fanSharedFloor$4,
	fanStopped: fanStopped$4,
	fanUnverified: fanUnverified$4,
	fanWiring: fanWiring$4,
	fans: fans$4,
	gameCommunity: gameCommunity$4,
	gameCpuNote: gameCpuNote$4,
	gameCurrent: gameCurrent$4,
	gameNoProfile: gameNoProfile$4,
	gameNotRunning: gameNotRunning$4,
	gameProfileActive: gameProfileActive$4,
	gameProfileApplied: gameProfileApplied$4,
	gameProfileNotApplied: gameProfileNotApplied$4,
	gameProfileRestored: gameProfileRestored$4,
	gameProfileSave: gameProfileSave$4,
	gameProfilesAction: gameProfilesAction$4,
	gameProfilesFailed: gameProfilesFailed$4,
	gameSavedShort: gameSavedShort$4,
	gamesEmpty: gamesEmpty$4,
	gddr6Action: gddr6Action$4,
	gddr6Failed: gddr6Failed$4,
	gddr6LiveButton: gddr6LiveButton$4,
	gddr6LiveLeft: gddr6LiveLeft$4,
	gddr6Monitoring: gddr6Monitoring$4,
	gddr6MonitoringHint: gddr6MonitoringHint$4,
	gddr6Off: gddr6Off$4,
	gddr6PatchButton: gddr6PatchButton$4,
	gddr6PatchConfirm: gddr6PatchConfirm$4,
	gddr6PatchInactive: gddr6PatchInactive$4,
	gddr6PatchOk: gddr6PatchOk$4,
	gddr6PatchTitle: gddr6PatchTitle$4,
	gddr6Patching: gddr6Patching$4,
	gddr6Unavailable: gddr6Unavailable$4,
	governor: governor$4,
	governorConflict: governorConflict$4,
	governorMissing: governorMissing$4,
	governorService: governorService$4,
	governorStopped: governorStopped$4,
	governorUnresponsive: governorUnresponsive$4,
	gpuAction: gpuAction$4,
	gpuActiveRange: gpuActiveRange$4,
	gpuBusyCause: gpuBusyCause$4,
	gpuBusyFailed: gpuBusyFailed$4,
	gpuBusyGuidance: gpuBusyGuidance$4,
	gpuCause: gpuCause$4,
	gpuConflictFailed: gpuConflictFailed$4,
	gpuDbusAction: gpuDbusAction$4,
	gpuDbusCause: gpuDbusCause$4,
	gpuDbusFailed: gpuDbusFailed$4,
	gpuDetails: gpuDetails$4,
	gpuFabricClock: gpuFabricClock$4,
	gpuLive: gpuLive$4,
	gpuMemoryClock: gpuMemoryClock$4,
	gpuOperationFailed: gpuOperationFailed$4,
	gpuRangeAction: gpuRangeAction$4,
	gpuRangeCause: gpuRangeCause$4,
	gpuRangeFailed: gpuRangeFailed$4,
	gpuResets: gpuResets$4,
	gpuResetsHint: gpuResetsHint$4,
	gpuResetsNone: gpuResetsNone$4,
	gpuServiceAction: gpuServiceAction$4,
	gpuServiceFailed: gpuServiceFailed$4,
	gpuSocClock: gpuSocClock$4,
	gpuValidatedRange: gpuValidatedRange$4,
	gpuVerifyFailed: gpuVerifyFailed$4,
	gpuVoltage: gpuVoltage$4,
	gpuVoltageFailed: gpuVoltageFailed$4,
	hardwareAction: hardwareAction$4,
	hardwareFailed: hardwareFailed$4,
	helperAction: helperAction$4,
	helperCause: helperCause$4,
	helperFailed: helperFailed$4,
	hide: hide$4,
	highFrequencyCyanOnly: highFrequencyCyanOnly$4,
	highFrequencyPoints: highFrequencyPoints$4,
	highFrequencyPointsHint: highFrequencyPointsHint$4,
	inputVoltage: inputVoltage$4,
	install: install$4,
	installExactProfile: installExactProfile$4,
	internalAction: internalAction$4,
	internalFailed: internalFailed$4,
	keep: keep$4,
	language: language$4,
	launchCoach: launchCoach$4,
	launchCoachHint: launchCoachHint$4,
	launchCoachNeedsProton: launchCoachNeedsProton$4,
	launchCoachNext: launchCoachNext$4,
	layoutGrid: layoutGrid$4,
	layoutList: layoutList$4,
	likelyCause: likelyCause$4,
	liveRoutingUnchanged: liveRoutingUnchanged$4,
	loadingCpu: loadingCpu$4,
	loadingGpu: loadingGpu$4,
	loadingTopology: loadingTopology$4,
	manualApplyWarning: manualApplyWarning$4,
	memory: memory$4,
	memoryAllocation: memoryAllocation$4,
	memoryAndVideo: memoryAndVideo$4,
	memoryBackingSwap: memoryBackingSwap$4,
	memoryFree: memoryFree$4,
	memoryMonitoring: memoryMonitoring$4,
	memoryVideo: memoryVideo$4,
	mode: mode$4,
	monitoring: monitoring$4,
	more: more$4,
	next: next$4,
	no: no$4,
	noResponseAction: noResponseAction$4,
	noResponseFailed: noResponseFailed$4,
	oberonBusy: oberonBusy$4,
	oberonIdle: oberonIdle$4,
	oberonReady: oberonReady$4,
	operationInProgress: operationInProgress$4,
	panelAppearance: panelAppearance$4,
	panelBack: panelBack$4,
	panelDefaultMonitor: panelDefaultMonitor$4,
	panelEntryView: panelEntryView$4,
	panelHome: panelHome$4,
	panelLastView: panelLastView$4,
	panelMemoryTimeout: panelMemoryTimeout$4,
	panelMinutesLeft: panelMinutesLeft$4,
	panelQuick: panelQuick$4,
	panelResetAppearance: panelResetAppearance$4,
	panelSelected: panelSelected$4,
	panelSensorGroup: panelSensorGroup$4,
	pending: pending$4,
	perGameProfiles: perGameProfiles$4,
	persistent: persistent$4,
	personalization: personalization$4,
	power: power$4,
	privilegeAction: privilegeAction$4,
	privilegeFailed: privilegeFailed$4,
	profileBalanced: profileBalanced$4,
	profileBenchmark: profileBenchmark$4,
	profileGaming: profileGaming$4,
	profileRecovery: profileRecovery$4,
	protocolAction: protocolAction$4,
	protocolCause: protocolCause$4,
	protocolFailed: protocolFailed$4,
	pythonAction: pythonAction$4,
	ramTotal: ramTotal$4,
	ramUsed: ramUsed$4,
	readOnly: readOnly$4,
	refreshInterval: refreshInterval$4,
	refreshIntervalHint: refreshIntervalHint$4,
	remove: remove$4,
	removeGame: removeGame$4,
	reportRecorded: reportRecorded$4,
	reportTarget: reportTarget$4,
	reportsClear: reportsClear$4,
	reportsEmpty: reportsEmpty$4,
	reportsSend: reportsSend$4,
	reportsSendAll: reportsSendAll$4,
	reportsSent: reportsSent$4,
	reportsTab: reportsTab$4,
	requestAction: requestAction$4,
	requestFailed: requestFailed$4,
	restartService: restartService$4,
	restore: restore$4,
	retryGuidance: retryGuidance$4,
	runAutomaticFirst: runAutomaticFirst$4,
	safeCuMinimum: safeCuMinimum$4,
	safeRange: safeRange$4,
	save: save$4,
	savedGames: savedGames$4,
	sensorInventory: sensorInventory$4,
	sensorLayout: sensorLayout$4,
	sensorReading: sensorReading$4,
	serviceNotInstalled: serviceNotInstalled$4,
	serviceRemovedBootProfile: serviceRemovedBootProfile$4,
	serviceRunningBoot: serviceRunningBoot$4,
	serviceRunningNoBoot: serviceRunningNoBoot$4,
	serviceStarting: serviceStarting$4,
	serviceStopped: serviceStopped$4,
	serviceStoppedBoot: serviceStoppedBoot$4,
	settingsTab: settingsTab$4,
	sleepActions: sleepActions$4,
	sleepDescPause: sleepDescPause$4,
	sleepDescS3: sleepDescS3$4,
	sleepDescS4: sleepDescS4$4,
	sleepDiskDesc: sleepDiskDesc$4,
	sleepDiskPlatform: sleepDiskPlatform$4,
	sleepDiskShutdown: sleepDiskShutdown$4,
	sleepDiskStorage: sleepDiskStorage$4,
	sleepEightCores: sleepEightCores$4,
	sleepHibernateDisk: sleepHibernateDisk$4,
	sleepHibernateNow: sleepHibernateNow$4,
	sleepHibernateStatus: sleepHibernateStatus$4,
	sleepInstallHint: sleepInstallHint$4,
	sleepInstant: sleepInstant$4,
	sleepLoading: sleepLoading$4,
	sleepMode: sleepMode$4,
	sleepModePause: sleepModePause$4,
	sleepModeS3: sleepModeS3$4,
	sleepModeS4: sleepModeS4$4,
	sleepModule: sleepModule$4,
	sleepNotInstalled: sleepNotInstalled$4,
	sleepNow: sleepNow$4,
	sleepOff: sleepOff$4,
	sleepPauseNow: sleepPauseNow$4,
	sleepPowerOff: sleepPowerOff$4,
	sleepReady: sleepReady$4,
	sleepRefresh: sleepRefresh$4,
	sleepResumeNow: sleepResumeNow$4,
	sleepShutdownDefault: sleepShutdownDefault$4,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$4,
	sleepShutdownWake: sleepShutdownWake$4,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$4,
	sleepStatus: sleepStatus$4,
	sleepTab: sleepTab$4,
	sleepThreads: sleepThreads$4,
	sleepTitle: sleepTitle$4,
	sleepUnlockedWarn: sleepUnlockedWarn$4,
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
	ttmAction: ttmAction$4,
	ttmApply: ttmApply$4,
	ttmApplyDescription: ttmApplyDescription$4,
	ttmCause: ttmCause$4,
	ttmFailed: ttmFailed$4,
	ttmGttOverride: ttmGttOverride$4,
	ttmHelp: ttmHelp$4,
	ttmKernelDefault: ttmKernelDefault$4,
	ttmLegacy: ttmLegacy$4,
	ttmLimit: ttmLimit$4,
	ttmNextBoot: ttmNextBoot$4,
	ttmNow: ttmNow$4,
	ttmReading: ttmReading$4,
	ttmSetElsewhere: ttmSetElsewhere$4,
	ttmSetElsewhereShort: ttmSetElsewhereShort$4,
	ttmTitle: ttmTitle$4,
	ttmUnavailable: ttmUnavailable$4,
	ttmVramPending: ttmVramPending$4,
	unavailable: unavailable$4,
	unchanged: unchanged$4,
	unknownCause: unknownCause$4,
	unlockFrequencies: unlockFrequencies$4,
	usage: usage$4,
	voltageApplyPoints: voltageApplyPoints$4,
	voltageConfirm: voltageConfirm$4,
	voltageCustom: voltageCustom$4,
	voltageDiscard: voltageDiscard$4,
	voltageGovernor: voltageGovernor$4,
	voltageHint: voltageHint$4,
	voltageLab: voltageLab$4,
	voltageNeedsCyan: voltageNeedsCyan$4,
	vramAction: vramAction$4,
	vramApply: vramApply$4,
	vramApplyDescription: vramApplyDescription$4,
	vramCurrentSize: vramCurrentSize$4,
	vramFailed: vramFailed$4,
	vramPartition: vramPartition$4,
	vramPending: vramPending$4,
	vramRebootRequired: vramRebootRequired$4,
	vramTtmConflict: vramTtmConflict$4,
	vramUnavailable: vramUnavailable$4,
	vrmUnavailable: vrmUnavailable$4,
	waitingForSample: waitingForSample$4,
	yes: yes$4
};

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
var backendFailed$3 = "Backend wtyczki napotkał nieoczekiwany błąd.";
var board$3 = "Płyta";
var boardSetup$3 = "Konfiguracja płyty";
var bootAfterRestart$3 = "Zadziała po ponownym uruchomieniu.";
var bootCh7218Fix$3 = "Napraw czarny ekran na CH7218";
var bootCh7218Vrr$3 = "Wymuś VRR na CH7218";
var bootCuWarning$3 = "Najpierw wyłącz usługę CU Live Manager. Użyj tej opcji tylko wtedy, gdy płyta działa stabilnie z 40 jednostkami obliczeniowymi.";
var bootDisableHdmi21$3 = "Wyłącz HDMI 2.1 i DSC";
var bootDisableMitigations$3 = "Wyłącz zabezpieczenia procesora";
var bootDisableRelink$3 = "Wyłącz odzyskiwanie obrazu";
var bootDisableSmt$3 = "Wyłącz SMT";
var bootDistro$3 = "Dystrybucja";
var bootDynamicUma$3 = "Dynamiczne UMA";
var bootDynamicUmaOptout$3 = "Wyłącz łatkę dynamicznej UMA 512 MiB";
var bootExternal$3 = "Ustawiono poza Control Center";
var bootForceDsc$3 = "Wymuś DSC na VMM7100";
var bootGddr6$3 = "Załaduj czujnik GDDR6 przy rozruchu";
var bootGddr6Warning$3 = "Czujnik GDDR6 współdzieli skrzynkę SMU z Cyan, gdy Cyan działa w trybie SMU.";
var bootHdr10$3 = "Stałe dane HDR10+ (eksperymentalne)";
var bootHdrFormat$3 = "54 cyfry szesnastkowe zaczynające się od 8b8490.";
var bootIntelIommu$3 = "Flaga Intel IOMMU (Anti-cheat / EAC)";
var bootIntelIommuWarning$3 = "Dodaje intel_iommu=on do parametrów jądra. Sprzęt AMD ignoruje tę flagę, ale Easy Anti-Cheat (np. Fortnite) wymaga jej obecności przy rozruchu. Zmiana zadziała po restarcie i można ją cofnąć w Control Center.";
var bootInvalidValue$3 = "Sprawdź format parametru.";
var bootIommu$3 = "Ścisły tryb IOMMU (Anti-cheat / EAC)";
var bootIommuWarning$3 = "Dodaje iommu.passthrough=0 do parametrów jądra, wymagane przez Easy Anti-Cheat (np. Fortnite) w systemie Linux. Upewnij się, że poprawka IOMMU GPU od Ciphay jest zainstalowana, aby GPU BC-250 pozostało w trybie identity. Zmiana zadziała po restarcie i można ją cofnąć w Control Center.";
var bootIsUnsupported$3 = "Niedostępne w bieżącym jądrze";
var bootKexec$3 = "Wyłącz kexec przy rozruchu (Anti-cheat / EAC)";
var bootKexecWarning$3 = "Ustawia sysctl.kernel.kexec_load_disabled=1 w wierszu poleceń jądra, aby działającego jądra nie można było zastąpić przez kexec. Wymagane przez Easy Anti-Cheat (np. Fortnite) w systemie Linux. Zmiana zacznie obowiązywać po ponownym uruchomieniu i można ją przywrócić w Control Center.";
var bootLoader$3 = "Program rozruchowy";
var bootLoading$3 = "Sprawdzanie opcji rozruchu…";
var bootLockdown$3 = "Blokada jądra · integrity (Anti-cheat / EAC)";
var bootLockdownWarning$3 = "Dodaje lockdown=integrity do parametrów jądra, aby zablokować niepodpisane modyfikacje jądra, wymagane przez Easy Anti-Cheat (np. Fortnite) w systemie Linux. Uwaga: gdy opcja jest aktywna, bezpośredni zapis przez flashrom jest zablokowany do czasu jej wyłączenia. Zmiana zadziała po restarcie i można ją cofnąć w Control Center.";
var bootLsm$3 = "Stos BPF LSM (Ubuntu 26.04 lub starsze · EAC)";
var bootLsmWarning$3 = "Dodaje lsm=landlock,lockdown,yama,integrity,apparmor,bpf do parametrów jądra. Easy Anti-Cheat Linux v2 wymaga tego na Ubuntu 26.04 lub starszych wraz z lockdown=integrity, iommu.passthrough=0 i sysctl.kernel.kexec_load_disabled=1. Zmiana zadziała po restarcie i można ją cofnąć w Control Center.";
var bootMastag$3 = "Opcje jądra MastaG";
var bootMitigationsWarning$3 = "Wyłączenie zabezpieczeń zmniejsza ochronę przed lukami procesora.";
var bootMuteMessages$3 = "Ukryj komunikaty rozruchu";
var bootNonHws$3 = "Użyj planisty GPU bez HWS";
var bootNvmePollQueues$3 = "Kolejki odpytywania NVMe (uśpienie S3)";
var bootParameters$3 = "Parametry rozruchu";
var bootPendingRestart$3 = "Oczekuje na ponowne uruchomienie";
var bootRecheck$3 = "Odśwież opcje rozruchu";
var bootRelink$3 = "Odzyskaj obraz przy rozruchu";
var bootRestoreDefault$3 = "Przywróć ustawienie domyślne";
var bootSmtLive$3 = "SMT teraz (bieżąca sesja)";
var bootSmtLiveNote$3 = "Przełącza wielowątkowość SMT natychmiast bez restartu; wraca do ustawień rozruchu przy kolejnym starcie.";
var bootSmuGuard$3 = "Chroń SMU przy rozruchu";
var bootUnlockCu$3 = "Odblokuj 40 jednostek obliczeniowych";
var bootUnsupported$3 = "Ta konfiguracja rozruchu nie jest tutaj obsługiwana. Sprawdź opcje w trybie pulpitu.";
var bootWgpFormat$3 = "Cztery maski szesnastkowe, np. 0x1,0x1,0x1,0x1.";
var bootWgpMask$3 = "Selektywna maska CU";
var busyAction$3 = "Poczekaj na zakończenie bieżącej operacji, odśwież i spróbuj jeszcze raz.";
var busyCause$3 = "Poprzednie naciśnięcie, przepływ pracy na komputerze stacjonarnym lub zewnętrzny zestaw narzędzi nadal powodują blokadę sprzętową.";
var busyFailed$3 = "Inna operacja BC250 jest nadal wykonywana.";
var cancel$3 = "Anuluj";
var channel$3 = "Kanał PWM";
var close$3 = "Odrzuć";
var communityAppliedAll$3 = "Zastosowano ustawienia społeczności dla gry {game}.";
var communityAppliedLaunch$3 = "Zaktualizowano opcje uruchamiania Steam dla tej gry.";
var communityAppliedProton$3 = "Ustawiono Proton na {tool}.";
var communityAppliedRadv$3 = "Reguła RADV w ~/.drirc jest aktywna";
var communityApplyAll$3 = "Apply fix";
var communityApplyLaunch$3 = "Apply launch";
var communityApplyProton$3 = "Set Proton";
var communityBackToList$3 = "All games";
var communityFrameGen$3 = "Frame Gen";
var communityFrameGenOn$3 = "Wł.";
var communityMastagHint$3 = "MastaG Proton automatycznie stosuje dopasowane ustawienia przy uruchamianiu gry.";
var communityMastagTitle$3 = "Ustawienia MastaG Proton";
var communityModeAll$3 = "All";
var communityModeAuto$3 = "Auto";
var communityModeMatching$3 = "Match";
var communityModeOff$3 = "Off";
var communityNoCompatibleInstalled$3 = "Żadnej z zainstalowanych gier Steam nie ma jeszcze w katalogach.";
var communityOverlayChoice$3 = "Zachowaj wybór nakładki";
var communityPresets$3 = "Community presets";
var communityPresetsEmpty$3 = "Nie znaleziono ustawień społeczności dla tej gry.";
var communityPresetsNotLoaded$3 = "Nie pobrano jeszcze katalogów. Odśwież je, aby sprawdzić ustawienia MastaG i społeczności.";
var communityPresetsPartial$3 = "Częściowe odświeżenie nie powiodło się: {sources}. Zachowano dane z pamięci podręcznej.";
var communityPresetsRefresh$3 = "Refresh catalogs";
var communityPresetsRefreshing$3 = "Refreshing…";
var communityPresetsUpdated$3 = "Catalogs updated.";
var communityRestore$3 = "Reset fix";
var communityRestored$3 = "Przywrócono ustawienia bez zmian społeczności dla tej gry.";
var communitySelectInstalled$3 = "Zainstalowane zgodne gry";
var communitySteamApiUnavailable$3 = "Interfejs Steam jest tutaj niedostępny. Zapisano regułę RADV. Zastosuj opcje Steam w trybie pulpitu.";
var communityUpscaler$3 = "Skalowanie";
var compatApply$3 = "Zastosuj kompatybilność";
var compatConfirm$3 = "Cyan uruchomi się ponownie, aby to zastosować. Jeśli odpowiadał, bieżący zakres częstotliwości zostanie przywrócony.";
var compatFixFrequency$3 = "Napraw częstotliwości";
var compatFixMetrics$3 = "Napraw metryki";
var compatHint$3 = "Dotykaj tego tylko wtedy, gdy odczyty powyżej wyglądają źle.";
var compatNeedsCyan$3 = "Zainstaluj Cyan (lub zatrzymaj Oberon) w trybie pulpitu, aby to zmienić.";
var compatProcessWarning$3 = "Odczyt process przechodzi przez każdy otwarty plik każdego programu. Gdy gra jest otwarta, Cyan przestaje odpowiadać: zakres, punkty +2000 MHz i laboratorium napięcia nie działają, dopóki gra się nie zamknie. busy-flag jest ustawieniem domyślnym.";
var compatSetMethod$3 = "Metoda governora";
var compatStaged$3 = "Cyan nie działa: zmiana zostanie zapisana, a Cyan uruchomi się z nią ponownie (jeśli jest włączony) lub użyje jej przy następnym starcie.";
var compatTemperature$3 = "Odczyt temperatury";
var compatTitle$3 = "Zgodność";
var compatUsage$3 = "Odczyt użycia";
var compute$3 = "JEDNOSTKI OBLICZENIOWE";
var contextAction$3 = "Na tym systemie używaj Centrum sterowania BC250 w trybie pulpitu.";
var contextFailed$3 = "Ten system nie może uruchomić Szybkiego dostępu.";
var controller$3 = "Kontroler";
var copied$3 = "Skopiowano szczegóły";
var copyDetails$3 = "Kopiuj szczegóły";
var copyFailed$3 = "Kopiowanie nie jest tu dostępne";
var couchApply$3 = "Zastosuj profil";
var couchMemoryTitle$3 = "Profile pamięci Couch 250";
var couchRestore$3 = "Przywróć poprzednie ustawienia";
var cpuApplyAuto$3 = "Zastosuj OC · automatyczna skala";
var cpuApplyManual$3 = "Zastosuj OC · skala ręczna";
var cpuApplying$3 = "Stosowanie podkręcania CPU";
var cpuCause$3 = "Detektor, zależność od stresu, pomocnik SMU lub wybrany profil nie zakończyły się pomyślnie.";
var cpuCoreLabel$3 = "Rdzeń";
var cpuCoreLocked$3 = "Zablokowany";
var cpuCoresSummary$3 = "{active}/{total} rdzeni · {threads} wątków";
var cpuDetectHelp$3 = "Kalibruje pod obciążeniem i stosuje dokładny wynik";
var cpuDetected$3 = "Wykryta konfiguracja";
var cpuEstimatedVid$3 = "Szacowany VID";
var cpuFrequency$3 = "Częstotliwość docelowa";
var cpuGuidance$3 = "Przejrzyj zatwierdzony profil w trybie pulpitu.";
var cpuHelperUnavailable$3 = "Chroniony moduł pomocniczy CPU jest niedostępny.";
var cpuLiveClock$3 = "Częstotliwość na żywo";
var cpuManual$3 = "Skala ręczna";
var cpuManualHelp$3 = "Wymaga automatycznego wykrywania przy tej częstotliwości";
var cpuModeBoot$3 = "Usługa startowa";
var cpuMonitorApplying$3 = "Chwileczkę: podkręcanie CPU do {target} MHz jest stosowane i testowane obciążeniem. Obserwuj temperatury w trakcie.";
var cpuNeedsDetection$3 = "Uruchom tymczasowe wykrywanie przed zastosowaniem lub zapisaniem profilu.";
var cpuNow$3 = "Bieżące taktowanie";
var cpuOcTitle$3 = "Podkręcanie";
var cpuOnBoot$3 = "Stosowane przy starcie";
var cpuOperationFailed$3 = "Operacja CPU nie powiodła się.";
var cpuPleaseWait$3 = "Proszę czekać · test trwa";
var cpuPresetBoardAverage$3 = "Przeciętna płyta";
var cpuPresetMidPoint$3 = "Punkt środkowy";
var cpuPresetSafeMaximum$3 = "Bezpieczne maksimum";
var cpuScale$3 = "Skala SMU";
var cpuServiceAction$3 = "Zainstaluj ją dopiero, gdy dokładny profil przejdzie test na żywo w tym uruchomieniu.";
var cpuServiceFailed$3 = "Usługa rozruchowa CPU nie zmieniła się.";
var cpuStatusUnavailable$3 = "Nie można odczytać chronionego stanu CPU.";
var cpuTarget$3 = "Cel";
var cpuTemperature$3 = "Temperatura";
var cpuThermalLimit$3 = "Limit temperatury";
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
var cuKernelAction$3 = "Wyłącz odblokowanie CU w jądrze w trybie pulpitu, aby zmienić tu routing.";
var cuKernelFailed$3 = "Jądro zarządza jednostkami Compute Units.";
var cuKernelManaged$3 = "Jądro BC-250 zarządza jednostkami obliczeniowymi (bc250_cc_write_mode=3) i odblokowało je wszystkie przy starcie. Ta karta jest tylko do odczytu; wyłącz odblokowanie CU przez jądro w trybie pulpitu, aby zmienić routing.";
var cuOperationFailed$3 = "Operacja CU nie powiodła się.";
var current$3 = "AKTUALNE";
var desktopCode$3 = "Kod pulpitu";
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
var exitStatus$3 = "Kod wyjścia";
var external$3 = "Topologia zmieniona poza Szybkim dostępem.";
var fan$3 = "FAN";
var fanBalanced$3 = "Zrównoważony";
var fanBoost$3 = "Wzmocniony";
var fanCause$3 = "Sterownik NCT, trasa hwmon, kanał PWM lub funkcja odczytu zapisu są niedostępne.";
var fanCurvePoints$3 = "Krzywa · {count} pkt";
var fanDeckyOverride$3 = "Tymczasowe sterowanie Decky";
var fanDesktopControl$3 = "Sterowanie z pulpitu";
var fanDesktopOverride$3 = "Ręczna zmiana z pulpitu";
var fanDesktopPresets$3 = "Profile pulpitu";
var fanExternalAction$3 = "Najpierw odzyskaj kontrolę na stronie Wentylatory w trybie pulpitu.";
var fanExternalFailed$3 = "Wentylator jest przekazany innemu programowi.";
var fanGuidance$3 = "Przywróć kanał do trybu automatycznego i spróbuj ponownie.";
var fanHottest$3 = "Najcieplejszy czujnik";
var fanLivePresets$3 = "Profile tymczasowe";
var fanManualControl$3 = "Ręczne sterowanie PWM";
var fanManualShort$3 = "Ręczne PWM";
var fanModeCurve$3 = "Krzywa";
var fanModeFirmware$3 = "BIOS";
var fanModeFixed$3 = "Stała";
var fanModeMix$3 = "Mieszanka";
var fanOperationFailed$3 = "Działanie wentylatora nie powiodło się.";
var fanOverview$3 = "Przegląd";
var fanPresets$3 = "Ustawienia wstępne";
var fanPresetsHint$3 = "Każde ustawienie ustawia razem aktywne wentylatory systemowe, nigdy PWM2 ani złącza oznaczonego jako pompa. Prędkości zaczynają się od 20 %.";
var fanPump$3 = "Pompa";
var fanPumpFloor$3 = "To złącze zasila pompę: nigdy nie pracuje poniżej 30 %.";
var fanPwmChannel$3 = "Złącza wentylatorów";
var fanQuiet$3 = "Cichy";
var fanResume$3 = "Wznów usługę wentylatorów";
var fanRpmObserved$3 = "RPMzauważony";
var fanServiceDrives$3 = "Tym złączem steruje usługa wentylatorów pulpitu. Prędkość ustawiona tutaj wstrzymuje ją, dopóki jej nie wznowisz.";
var fanSharedFloor$3 = "Decky stosuje co najmniej 20% w profilach stałej prędkości.";
var fanStopped$3 = "Wentylator zatrzymany";
var fanUnverified$3 = "okablowanie niezweryfikowane";
var fanWiring$3 = "PWM 2 jest kanałem domyślnym; przed zastosowaniem ręcznej prędkości sprawdź okablowanie pompy/wentylatora.";
var fans$3 = "Wentylatory";
var gameCommunity$3 = "Społeczność";
var gameCpuNote$3 = "CPU zachowuje bieżące ustawienia: jej podkręcenie jest wiarygodne dopiero po teście obciążeniowym, którego nie da się uruchamiać przy każdym starcie gry.";
var gameCurrent$3 = "W grze";
var gameNoProfile$3 = "Bez profilu: używa bieżących ustawień";
var gameNotRunning$3 = "Uruchom grę, aby przypisać jej własny profil GPU i wentylatorów.";
var gameProfileActive$3 = "AKTYWNY";
var gameProfileApplied$3 = "Zastosowano profil gry";
var gameProfileNotApplied$3 = "Nie zastosowano profilu gry";
var gameProfileRestored$3 = "Przywrócono poprzednie ustawienia";
var gameProfileSave$3 = "Zapisz dla tej gry";
var gameProfilesAction$3 = "Usuń grę, w którą już nie grasz, i zapisz ponownie.";
var gameProfilesFailed$3 = "Profil dla gry nie został zapisany.";
var gameSavedShort$3 = "Zapisane";
var gamesEmpty$3 = "Nie zapisano jeszcze żadnych gier.";
var gddr6Action$3 = "Wymaga firmware P3.0 i governora GPU, który zakończył uruchamianie.";
var gddr6Failed$3 = "Łatka temperatury GDDR6 nie została zastosowana.";
var gddr6LiveButton$3 = "Monitoruj na żywo";
var gddr6LiveLeft$3 = "Na żywo · zostało {minutes} min";
var gddr6Monitoring$3 = "Monitorowanie GDDR6";
var gddr6MonitoringHint$3 = "Odczytuje przez SMU temperaturę każdego układu pamięci, dopóki jest włączone, maksymalnie 10 minut; potem wyłącza się samo, jak w aplikacji na pulpit. SMU dzielą governor GPU i podkręcanie CPU.";
var gddr6Off$3 = "Monitorowanie wyłączone";
var gddr6PatchButton$3 = "Zastosuj łatkę GDDR6 (ten rozruch)";
var gddr6PatchConfirm$3 = "Zapisuje w SMU sprawdzoną łatkę bc250-memory-temperature, aby do następnego restartu można było odczytywać temperatury pamięci. Powstała przez inżynierię wsteczną i według autora nie jest w pełni zweryfikowana: błędny stan może zakłócić ruch GDDR6 i spowodować niestabilność lub zawieszenie. Tylko dla firmware P3.0; czeka, jeśli governor GPU się uruchamia.";
var gddr6PatchInactive$3 = "Łatka GDDR6 nie jest zastosowana w tym rozruchu.";
var gddr6PatchOk$3 = "Zastosuj łatkę";
var gddr6PatchTitle$3 = "Zastosować łatkę temperatury GDDR6?";
var gddr6Patching$3 = "Stosowanie łatki GDDR6…";
var gddr6Unavailable$3 = "Nie wykryto · najpierw zastosuj łatkę SMU w trybie pulpitu.";
var governor$3 = "Governor";
var governorConflict$3 = "Zarówno Cyan, jak i Oberon są aktywne. Zatrzymaj jeden w trybie pulpitu.";
var governorMissing$3 = "Włącz opcję Cyan lub Oberon w trybie pulpitu.";
var governorService$3 = "Usługa regulatora";
var governorStopped$3 = "Usługa governora nie działa. Użyj poniżej „Włącz usługę”.";
var governorUnresponsive$3 = "Cyan nie odpowiada (odczyt użycia \"process\" blokuje go przy uruchomionej grze). Sterowanie zakresem nie zadziała, dopóki nie odpowie; zmień odczyt użycia na busy-flag.";
var gpuAction$3 = "Odśwież stan GPU i zweryfikuj aktywny zarządca w trybie pulpitu.";
var gpuActiveRange$3 = "Aktywny zakres";
var gpuBusyCause$3 = "GPU nie znajduje się w stanie bezczynności wymaganym do tej zmiany Oberon.";
var gpuBusyFailed$3 = "GPU nie jest bezczynne.";
var gpuBusyGuidance$3 = "Poczekaj, aż GPU powróci do 1000 MHz, a następnie spróbuj ponownie.";
var gpuCause$3 = "Aktywny gubernator lub stan aktywnego sprzętu nie zweryfikował żądanej zmiany.";
var gpuConflictFailed$3 = "Cyan i Oberon są aktywne jednocześnie.";
var gpuDbusAction$3 = "W trybie stacjonarnym pozostaw aktywny jeden regulator i poczekaj, aż D-Bus wyświetli komunikat Połączono.";
var gpuDbusCause$3 = "Cyan jest zatrzymany, nadal się uruchamia, jest błędnie skonfigurowany lub powoduje konflikt z Oberon.";
var gpuDbusFailed$3 = "Elementy sterujące GPU nie są gotowe.";
var gpuDetails$3 = "Szczegóły";
var gpuFabricClock$3 = "Zegar fabric";
var gpuLive$3 = "Na żywo GPU";
var gpuMemoryClock$3 = "Zegar pamięci";
var gpuOperationFailed$3 = "Operacja GPU nie powiodła się.";
var gpuRangeAction$3 = "Odśwież i wybierz jeden z aktualnie wyświetlanych profili GPU lub bezpiecznych punktów.";
var gpuRangeCause$3 = "Żądany punkt znajduje się poza bezpieczną tabelą zgłoszoną przez aktywnego gubernatora.";
var gpuRangeFailed$3 = "Wybrany zakres GPU nie jest teraz obsługiwany.";
var gpuResets$3 = "Resety GPU";
var gpuResetsHint$3 = "Dziennik jądra pokazuje, że GPU zawieszał się od startu systemu. Szczegóły są w GPU › Szczegóły.";
var gpuResetsNone$3 = "Brak od uruchomienia";
var gpuServiceAction$3 = "W trybie pulpitu zostaw włączony tylko jeden governor i sprawdź stan jego usługi.";
var gpuServiceFailed$3 = "Usługa governora GPU nie zmieniła się.";
var gpuSocClock$3 = "Zegar SoC";
var gpuValidatedRange$3 = "Zweryfikowany zakres";
var gpuVerifyFailed$3 = "GPU nie potwierdziło zmiany.";
var gpuVoltage$3 = "Napięcie";
var gpuVoltageFailed$3 = "Krzywa napięcia GPU nie została zmieniona.";
var hardwareAction$3 = "Uruchom ponownie z jądrem BC250 i sprawdź, czy GPU (1002:13fe) jest na liście.";
var hardwareFailed$3 = "Nie wykryto sprzętu BC-250.";
var helperAction$3 = "Zainstaluj ponownie Centrum sterowania BC250 z trybu pulpitu i napraw Szybki dostęp.";
var helperCause$3 = "Pomocnik jest nieobecny, ma nieprawidłowe uprawnienia roota lub może zostać zmodyfikowany przez innego użytkownika.";
var helperFailed$3 = "Brak chronionego programu pomocniczego BC250 lub jest on niebezpieczny.";
var hide$3 = "Ukryj szczegóły";
var highFrequencyCyanOnly$3 = "Dostępne tylko przy aktywnym governorze Cyan.";
var highFrequencyPoints$3 = "Punkty TOML powyżej 2000 MHz";
var highFrequencyPointsHint$3 = "Eksperymentalne. Stabilność nie jest gwarantowana i może spowodować awarię ekranu lub systemu. To tylko edytuje plik TOML; nie zmienia aktywnego zakresu GPU.";
var inputVoltage$3 = "Wejście";
var install$3 = "Zainstaluj usługę";
var installExactProfile$3 = "Zainstalowany zostanie tylko dokładnie ten profil, który został zastosowany i zweryfikowany podczas tego rozruchu.";
var internalAction$3 = "Spróbuj jeszcze raz; jeśli to się powtórzy, skopiuj szczegóły dla wsparcia.";
var internalFailed$3 = "Pomocnik zatrzymał się nieoczekiwanie.";
var keep$3 = "Utrzymuj cel";
var language$3 = "Język";
var launchCoach$3 = "Asystent pierwszego uruchomienia";
var launchCoachHint$3 = "Oferuje konfigurację zgodnej gry przy pierwszym uruchomieniu.";
var launchCoachNeedsProton$3 = "Wybierz zainstalowany Proton MastaG, aby użyć tych opcji graficznych.";
var launchCoachNext$3 = "Zapisane ustawienia zostaną zastosowane przy kolejnym uruchomieniu gry.";
var layoutGrid$3 = "Siatka";
var layoutList$3 = "Lista";
var likelyCause$3 = "Prawdopodobna przyczyna";
var liveRoutingUnchanged$3 = "Trasowanie na żywo nie ulegnie zmianie.";
var loadingCpu$3 = "Odczytywanie pomocnika CPU i danych telemetrycznych…";
var loadingGpu$3 = "Odczytywanie stanu GPU…";
var loadingTopology$3 = "Odczytywanie topologii WGP…";
var manualApplyWarning$3 = "Testowane obciążeniem jak na pulpicie: kroki co 100 MHz do wykrytej częstotliwości z tą skalą (ok. 1–2 min). Jeśli krok się nie powiedzie, przywracany jest wykryty profil. Obserwuj temperaturę przed instalacją usługi.";
var memory$3 = "PAMIĘĆ";
var memoryAllocation$3 = "Przydział";
var memoryAndVideo$3 = "Pamięć i wideo";
var memoryBackingSwap$3 = "Swap na dysku";
var memoryFree$3 = "Dostępne";
var memoryMonitoring$3 = "Monitorowanie pamięci";
var memoryVideo$3 = "Grafika";
var mode$3 = "Tryb";
var monitoring$3 = "Monitorowanie";
var more$3 = "Więcej częstotliwości";
var next$3 = "Następny krok";
var no$3 = "Nie";
var noResponseAction$3 = "Zamknij i otwórz ponownie Szybki dostęp; jeśli to się powtórzy, uruchom ponownie Decky Loader.";
var noResponseFailed$3 = "Backend wtyczki nie odpowiedział.";
var oberonBusy$3 = "Poczekaj, aż GPU powróci do 1000 MHz";
var oberonIdle$3 = "Tylko bezczynne zmiany";
var oberonReady$3 = "Gotowy na zmianę";
var operationInProgress$3 = "Trwa operacja; stan GPU/CU wróci po jej zakończeniu.";
var panelAppearance$3 = "Wygląd";
var panelBack$3 = "Wróć";
var panelDefaultMonitor$3 = "Domyślna grupa czujników";
var panelEntryView$3 = "Otwieraj szybki dostęp na";
var panelHome$3 = "Menu główne";
var panelLastView$3 = "Ostatnia strona";
var panelMemoryTimeout$3 = "Czas pomiaru GDDR6";
var panelMinutesLeft$3 = "Pozostało {minutes} min";
var panelQuick$3 = "Szybki dostęp";
var panelResetAppearance$3 = "Przywróć wygląd";
var panelSelected$3 = "Wybrano";
var panelSensorGroup$3 = "Grupa czujników";
var pending$3 = "w toku";
var perGameProfiles$3 = "Profile dla gier";
var persistent$3 = "Trwałe";
var personalization$3 = "Personalizacja";
var power$3 = "ZASILANIE";
var privilegeAction$3 = "Uruchom ponownie Decky Loader; jeśli to się powtórzy, zainstaluj ponownie Szybki dostęp z trybu pulpitu.";
var privilegeFailed$3 = "Szybki dostęp nie działa z uprawnieniami roota.";
var profileBalanced$3 = "Zrównoważony";
var profileBenchmark$3 = "Benchmark";
var profileGaming$3 = "Gry";
var profileRecovery$3 = "Odzyskiwanie";
var protocolAction$3 = "Napraw Szybki dostęp w trybie pulpitu, a następnie uruchom ponownie moduł ładujący Decky.";
var protocolCause$3 = "Zaktualizowano tylko część Centrum sterowania BC250 lub Decky pozostawił działający starszy proces wtyczek.";
var protocolFailed$3 = "Szybki dostęp i jego pomocnik to różne wersje.";
var pythonAction$3 = "Pomocnik wymaga Pythona 3.11 lub nowszego; zaktualizuj system i zainstaluj ponownie z trybu pulpitu.";
var ramTotal$3 = "RAM całkowity";
var ramUsed$3 = "Użyta RAM";
var readOnly$3 = "tylko czytać";
var refreshInterval$3 = "Częstotliwość odświeżania";
var refreshIntervalHint$3 = "Określa, jak często odświeżana jest karta Monitorowanie i czujniki GDDR6. Nie wpływa na szybkość zastosowania zmiany.";
var remove$3 = "Usuń usługę";
var removeGame$3 = "Usuń";
var reportRecorded$3 = "Zapisano";
var reportTarget$3 = "Akcja / cel";
var reportsClear$3 = "Wyczyść";
var reportsEmpty$3 = "Brak zapisanych błędów.";
var reportsSend$3 = "Wyślij raport";
var reportsSendAll$3 = "Wyślij wszystkie";
var reportsSent$3 = "Wysłano raport: {id}";
var reportsTab$3 = "Raporty";
var requestAction$3 = "Zamknij i otwórz ponownie Szybki dostęp, a potem wybierz jedną z pokazanych wartości.";
var requestFailed$3 = "Panel poprosił o wartość, która nie jest oferowana.";
var restartService$3 = "Uruchom usługę ponownie";
var restore$3 = "Przywróć stan aktywny";
var retryGuidance$3 = "Poczekaj kilka sekund i spróbuj ponownie.";
var runAutomaticFirst$3 = "Najpierw uruchom automatyczne skalowanie";
var safeCuMinimum$3 = "Szybki dostęp zapewnia bezpieczne minimum 24 CU.";
var safeRange$3 = "zatwierdzony zakres";
var save$3 = "Zapisz wybór";
var savedGames$3 = "Zapisane gry";
var sensorInventory$3 = "Lista czujników jądra";
var sensorLayout$3 = "Układ czujników";
var sensorReading$3 = "Odczyt czujników…";
var serviceNotInstalled$3 = "Nie zainstalowano usługi regulatora. Przygotuj ją w trybie pulpitu.";
var serviceRemovedBootProfile$3 = "Usługa zostaje usunięta; wykryty profil pozostaje dostępny podczas tego rozruchu.";
var serviceRunningBoot$3 = "Działa · uruchamia się przy starcie";
var serviceRunningNoBoot$3 = "Działa · nie włączona przy starcie";
var serviceStarting$3 = "Uruchamianie lub błąd uruchamiania · ponawianie";
var serviceStopped$3 = "Zatrzymana · wyłączona przy starcie";
var serviceStoppedBoot$3 = "Zatrzymana · włączona przy starcie";
var settingsTab$3 = "Ustawienia";
var sleepActions$3 = "SZYBKIE DZIAŁANIA";
var sleepDescPause$3 = "Szybka pauza: wstrzymuje grę (SIGSTOP), wycisza dźwięk, usypia telewizor i spowalnia wentylatory (ochrona przy 65 °C). Natychmiastowe wznowienie z zachowaniem wszystkich rdzeni.";
var sleepDescS3$3 = "ACPI S3 (~10 W): uśpienie w mniej niż 1 s, wybudzenie w około 6–15 s. Gra i sesja pozostają aktywne.";
var sleepDescS4$3 = "Hibernacja S4 (~5,5 W): zapisuje zawartość RAM na dysku i wyłącza komputer. Zachowuje wszystkie odblokowane rdzenie.";
var sleepDiskDesc$3 = "Wybierz „Wyłączenie”, jeśli po hibernacji w trybie „Platforma” (ACPI) wentylatory lub diody nadal działają.";
var sleepDiskPlatform$3 = "Platforma";
var sleepDiskShutdown$3 = "Wyłączenie";
var sleepDiskStorage$3 = "Na dysk";
var sleepEightCores$3 = "8 rdzeni";
var sleepHibernateDisk$3 = "WYŁĄCZANIE PO HIBERNACJI S4";
var sleepHibernateNow$3 = "Hibernuj (S4)";
var sleepHibernateStatus$3 = "Hibernacja S4";
var sleepInstallHint$3 = "Zainstaluj go w BC250 Control Center → Ustawienia dodatkowe → Zgodność → System.";
var sleepInstant$3 = "Natychmiast";
var sleepLoading$3 = "Sprawdzanie uśpienia…";
var sleepMode$3 = "TRYB PRZYCISKU UŚPIENIA";
var sleepModePause$3 = "Pauza";
var sleepModeS3$3 = "S3";
var sleepModeS4$3 = "S4";
var sleepModule$3 = "Moduł bc250_pm";
var sleepNotInstalled$3 = "Nie zainstalowano usługi uśpienia";
var sleepNow$3 = "Uśpij teraz";
var sleepOff$3 = "Wyłączone";
var sleepPauseNow$3 = "Szybka pauza";
var sleepPowerOff$3 = "ZACHOWANIE PRZY WYŁĄCZANIU";
var sleepReady$3 = "Gotowe";
var sleepRefresh$3 = "Odśwież stan";
var sleepResumeNow$3 = "Wznów po pauzie";
var sleepShutdownDefault$3 = "Normalne";
var sleepShutdownDefaultDesc$3 = "Standardowe wyłączenie S5 z wyłączonym wybudzaniem przez GPE, aby zapobiec samoczynnemu włączaniu.";
var sleepShutdownWake$3 = "Wybudzanie przez USB";
var sleepShutdownWakeDesc$3 = "Korzysta z S4 z zram (~5 W). Przewodowy pad lub odbiornik 2,4 GHz w niebieskim porcie USB 3.0 może włączyć płytę.";
var sleepStatus$3 = "GOTOWOŚĆ PO URUCHOMIENIU";
var sleepTab$3 = "Uśpienie";
var sleepThreads$3 = "Wątki CPU";
var sleepTitle$3 = "NATYWNE UŚPIENIE";
var sleepUnlockedWarn$3 = "Po odblokowaniu 8 rdzeni wybudzenie z S3 pozostawia tylko 6 do następnego restartu. S4 lub szybka pauza zachowują wszystkie 8.";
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
var ttmAction$3 = "Przeczytaj przyczynę w sekcji Limit pamięci GPU i spróbuj ponownie, gdy program rozruchowy lub rpm-ostree będzie wolny.";
var ttmApply$3 = "Zastosuj limit";
var ttmApplyDescription$3 = "Zapisywany jako argument rozruchu jądra, ten sam, którego używa aplikacja na pulpit. W Bazzite rpm-ostree tworzy nowe wdrożenie, co może potrwać minutę.";
var ttmCause$3 = "Ten system nie może zachować argumentu rozruchu, inne narzędzie już ustawiło limit albo program rozruchowy lub rpm-ostree odrzucił zmianę.";
var ttmFailed$3 = "Nie udało się zmienić limitu pamięci GPU.";
var ttmGttOverride$3 = "Ustawiono amdgpu.gttsize={value}, który zastępuje ten limit; najpierw go usuń.";
var ttmHelp$3 = "Ile pamięci systemowej GPU może użyć ponad swoją VRAM (GTT). Gry, którym brakuje VRAM, korzystają z niej.";
var ttmKernelDefault$3 = "Domyślne jądra";
var ttmLegacy$3 = "Starsza wersja Control Center ustawia limit przy każdym rozruchu; zastosuj lub przywróć raz, aby przenieść go do argumentu rozruchu.";
var ttmLimit$3 = "Limit TTM";
var ttmNextBoot$3 = "Następny rozruch";
var ttmNow$3 = "GTT teraz";
var ttmReading$3 = "Odczyt limitu pamięci GPU…";
var ttmSetElsewhere$3 = "Ten limit ustawiono poza Control Center i pozostaje bez zmian.";
var ttmSetElsewhereShort$3 = "ustawione gdzie indziej";
var ttmTitle$3 = "LIMIT PAMIĘCI GPU";
var ttmUnavailable$3 = "W tym systemie nie można ustawić limitu pamięci GPU.";
var ttmVramPending$3 = "Czeka nowy rozmiar VRAM: po następnym rozruchu będzie {size} pamięci systemowej, więc większe limity nie są oferowane.";
var unavailable$3 = "niedostępne";
var unchanged$3 = "Bez zmian";
var unknownCause$3 = "Szybki dostęp otrzymał błąd, który nie pasuje jeszcze do znanego komponentu.";
var unlockFrequencies$3 = "Odblokuj częstotliwości";
var usage$3 = "Obciążenie";
var voltageApplyPoints$3 = "Zastosuj punkty";
var voltageConfirm$3 = "Governor Cyan uruchomi się ponownie, aby odczytać nową krzywą, a potem przywróci bieżący zakres częstotliwości. Sprawdź stabilność, zanim na niej polegniesz.";
var voltageCustom$3 = "Własna";
var voltageDiscard$3 = "Odrzuć";
var voltageGovernor$3 = "Governor";
var voltageHint$3 = "Dodaje napięcie tylko punktom od 2000 MHz. Poniżej zmienisz jeden punkt krokiem 5 mV; wartość governora jest minimum.";
var voltageLab$3 = "Laboratorium napięcia";
var voltageNeedsCyan$3 = "Uruchom governor Cyan, aby zmienić krzywą napięcia.";
var vramAction$3 = "Wybierz jeden z oferowanych rozmiarów; jeśli to się powtórzy, zastosuj go z trybu pulpitu.";
var vramApply$3 = "Zastosuj VRAM";
var vramApplyDescription$3 = "Zapisuje przydział VRAM bezpośrednio do CMOS. Taktowanie i czasy pamięci pozostają bez zmian.";
var vramCurrentSize$3 = "Bieżący rozmiar";
var vramFailed$3 = "Nie udało się zmienić rozmiaru VRAM.";
var vramPartition$3 = "PODZIAŁ VRAM";
var vramPending$3 = "Zmiana oczekująca";
var vramRebootRequired$3 = "Zaczyna działać po następnym restarcie.";
var vramTtmConflict$3 = "Limit pamięci GPU ustawiony na następny rozruch ({limit}) jest większy niż {size} pamięci systemowej, które zostawia ten rozmiar VRAM. Potem obniż limit.";
var vramUnavailable$3 = "Podział VRAM jest niedostępny w tym systemie.";
var vrmUnavailable$3 = "Nie wykryto · sprawdź instrukcję czujnika zasilania.";
var waitingForSample$3 = "Oczekiwanie na odczyt";
var yes$3 = "Tak";
var pl = {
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
	backendFailed: backendFailed$3,
	board: board$3,
	boardSetup: boardSetup$3,
	bootAfterRestart: bootAfterRestart$3,
	bootCh7218Fix: bootCh7218Fix$3,
	bootCh7218Vrr: bootCh7218Vrr$3,
	bootCuWarning: bootCuWarning$3,
	bootDisableHdmi21: bootDisableHdmi21$3,
	bootDisableMitigations: bootDisableMitigations$3,
	bootDisableRelink: bootDisableRelink$3,
	bootDisableSmt: bootDisableSmt$3,
	bootDistro: bootDistro$3,
	bootDynamicUma: bootDynamicUma$3,
	bootDynamicUmaOptout: bootDynamicUmaOptout$3,
	bootExternal: bootExternal$3,
	bootForceDsc: bootForceDsc$3,
	bootGddr6: bootGddr6$3,
	bootGddr6Warning: bootGddr6Warning$3,
	bootHdr10: bootHdr10$3,
	bootHdrFormat: bootHdrFormat$3,
	bootIntelIommu: bootIntelIommu$3,
	bootIntelIommuWarning: bootIntelIommuWarning$3,
	bootInvalidValue: bootInvalidValue$3,
	bootIommu: bootIommu$3,
	bootIommuWarning: bootIommuWarning$3,
	bootIsUnsupported: bootIsUnsupported$3,
	bootKexec: bootKexec$3,
	bootKexecWarning: bootKexecWarning$3,
	bootLoader: bootLoader$3,
	bootLoading: bootLoading$3,
	bootLockdown: bootLockdown$3,
	bootLockdownWarning: bootLockdownWarning$3,
	bootLsm: bootLsm$3,
	bootLsmWarning: bootLsmWarning$3,
	bootMastag: bootMastag$3,
	bootMitigationsWarning: bootMitigationsWarning$3,
	bootMuteMessages: bootMuteMessages$3,
	bootNonHws: bootNonHws$3,
	bootNvmePollQueues: bootNvmePollQueues$3,
	bootParameters: bootParameters$3,
	bootPendingRestart: bootPendingRestart$3,
	bootRecheck: bootRecheck$3,
	bootRelink: bootRelink$3,
	bootRestoreDefault: bootRestoreDefault$3,
	bootSmtLive: bootSmtLive$3,
	bootSmtLiveNote: bootSmtLiveNote$3,
	bootSmuGuard: bootSmuGuard$3,
	bootUnlockCu: bootUnlockCu$3,
	bootUnsupported: bootUnsupported$3,
	bootWgpFormat: bootWgpFormat$3,
	bootWgpMask: bootWgpMask$3,
	busyAction: busyAction$3,
	busyCause: busyCause$3,
	busyFailed: busyFailed$3,
	cancel: cancel$3,
	channel: channel$3,
	close: close$3,
	communityAppliedAll: communityAppliedAll$3,
	communityAppliedLaunch: communityAppliedLaunch$3,
	communityAppliedProton: communityAppliedProton$3,
	communityAppliedRadv: communityAppliedRadv$3,
	communityApplyAll: communityApplyAll$3,
	communityApplyLaunch: communityApplyLaunch$3,
	communityApplyProton: communityApplyProton$3,
	communityBackToList: communityBackToList$3,
	communityFrameGen: communityFrameGen$3,
	communityFrameGenOn: communityFrameGenOn$3,
	communityMastagHint: communityMastagHint$3,
	communityMastagTitle: communityMastagTitle$3,
	communityModeAll: communityModeAll$3,
	communityModeAuto: communityModeAuto$3,
	communityModeMatching: communityModeMatching$3,
	communityModeOff: communityModeOff$3,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled$3,
	communityOverlayChoice: communityOverlayChoice$3,
	communityPresets: communityPresets$3,
	communityPresetsEmpty: communityPresetsEmpty$3,
	communityPresetsNotLoaded: communityPresetsNotLoaded$3,
	communityPresetsPartial: communityPresetsPartial$3,
	communityPresetsRefresh: communityPresetsRefresh$3,
	communityPresetsRefreshing: communityPresetsRefreshing$3,
	communityPresetsUpdated: communityPresetsUpdated$3,
	communityRestore: communityRestore$3,
	communityRestored: communityRestored$3,
	communitySelectInstalled: communitySelectInstalled$3,
	communitySteamApiUnavailable: communitySteamApiUnavailable$3,
	communityUpscaler: communityUpscaler$3,
	compatApply: compatApply$3,
	compatConfirm: compatConfirm$3,
	compatFixFrequency: compatFixFrequency$3,
	compatFixMetrics: compatFixMetrics$3,
	compatHint: compatHint$3,
	compatNeedsCyan: compatNeedsCyan$3,
	compatProcessWarning: compatProcessWarning$3,
	compatSetMethod: compatSetMethod$3,
	compatStaged: compatStaged$3,
	compatTemperature: compatTemperature$3,
	compatTitle: compatTitle$3,
	compatUsage: compatUsage$3,
	compute: compute$3,
	contextAction: contextAction$3,
	contextFailed: contextFailed$3,
	controller: controller$3,
	copied: copied$3,
	copyDetails: copyDetails$3,
	copyFailed: copyFailed$3,
	couchApply: couchApply$3,
	couchMemoryTitle: couchMemoryTitle$3,
	couchRestore: couchRestore$3,
	cpuApplyAuto: cpuApplyAuto$3,
	cpuApplyManual: cpuApplyManual$3,
	cpuApplying: cpuApplying$3,
	cpuCause: cpuCause$3,
	cpuCoreLabel: cpuCoreLabel$3,
	cpuCoreLocked: cpuCoreLocked$3,
	cpuCoresSummary: cpuCoresSummary$3,
	cpuDetectHelp: cpuDetectHelp$3,
	cpuDetected: cpuDetected$3,
	cpuEstimatedVid: cpuEstimatedVid$3,
	cpuFrequency: cpuFrequency$3,
	cpuGuidance: cpuGuidance$3,
	cpuHelperUnavailable: cpuHelperUnavailable$3,
	cpuLiveClock: cpuLiveClock$3,
	cpuManual: cpuManual$3,
	cpuManualHelp: cpuManualHelp$3,
	cpuModeBoot: cpuModeBoot$3,
	cpuMonitorApplying: cpuMonitorApplying$3,
	cpuNeedsDetection: cpuNeedsDetection$3,
	cpuNow: cpuNow$3,
	cpuOcTitle: cpuOcTitle$3,
	cpuOnBoot: cpuOnBoot$3,
	cpuOperationFailed: cpuOperationFailed$3,
	cpuPleaseWait: cpuPleaseWait$3,
	cpuPresetBoardAverage: cpuPresetBoardAverage$3,
	cpuPresetMidPoint: cpuPresetMidPoint$3,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$3,
	cpuScale: cpuScale$3,
	cpuServiceAction: cpuServiceAction$3,
	cpuServiceFailed: cpuServiceFailed$3,
	cpuStatusUnavailable: cpuStatusUnavailable$3,
	cpuTarget: cpuTarget$3,
	cpuTemperature: cpuTemperature$3,
	cpuThermalLimit: cpuThermalLimit$3,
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
	cuKernelAction: cuKernelAction$3,
	cuKernelFailed: cuKernelFailed$3,
	cuKernelManaged: cuKernelManaged$3,
	cuOperationFailed: cuOperationFailed$3,
	current: current$3,
	desktopCode: desktopCode$3,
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
	exitStatus: exitStatus$3,
	external: external$3,
	fan: fan$3,
	fanBalanced: fanBalanced$3,
	fanBoost: fanBoost$3,
	fanCause: fanCause$3,
	fanCurvePoints: fanCurvePoints$3,
	fanDeckyOverride: fanDeckyOverride$3,
	fanDesktopControl: fanDesktopControl$3,
	fanDesktopOverride: fanDesktopOverride$3,
	fanDesktopPresets: fanDesktopPresets$3,
	fanExternalAction: fanExternalAction$3,
	fanExternalFailed: fanExternalFailed$3,
	fanGuidance: fanGuidance$3,
	fanHottest: fanHottest$3,
	fanLivePresets: fanLivePresets$3,
	fanManualControl: fanManualControl$3,
	fanManualShort: fanManualShort$3,
	fanModeCurve: fanModeCurve$3,
	fanModeFirmware: fanModeFirmware$3,
	fanModeFixed: fanModeFixed$3,
	fanModeMix: fanModeMix$3,
	fanOperationFailed: fanOperationFailed$3,
	fanOverview: fanOverview$3,
	fanPresets: fanPresets$3,
	fanPresetsHint: fanPresetsHint$3,
	fanPump: fanPump$3,
	fanPumpFloor: fanPumpFloor$3,
	fanPwmChannel: fanPwmChannel$3,
	fanQuiet: fanQuiet$3,
	fanResume: fanResume$3,
	fanRpmObserved: fanRpmObserved$3,
	fanServiceDrives: fanServiceDrives$3,
	fanSharedFloor: fanSharedFloor$3,
	fanStopped: fanStopped$3,
	fanUnverified: fanUnverified$3,
	fanWiring: fanWiring$3,
	fans: fans$3,
	gameCommunity: gameCommunity$3,
	gameCpuNote: gameCpuNote$3,
	gameCurrent: gameCurrent$3,
	gameNoProfile: gameNoProfile$3,
	gameNotRunning: gameNotRunning$3,
	gameProfileActive: gameProfileActive$3,
	gameProfileApplied: gameProfileApplied$3,
	gameProfileNotApplied: gameProfileNotApplied$3,
	gameProfileRestored: gameProfileRestored$3,
	gameProfileSave: gameProfileSave$3,
	gameProfilesAction: gameProfilesAction$3,
	gameProfilesFailed: gameProfilesFailed$3,
	gameSavedShort: gameSavedShort$3,
	gamesEmpty: gamesEmpty$3,
	gddr6Action: gddr6Action$3,
	gddr6Failed: gddr6Failed$3,
	gddr6LiveButton: gddr6LiveButton$3,
	gddr6LiveLeft: gddr6LiveLeft$3,
	gddr6Monitoring: gddr6Monitoring$3,
	gddr6MonitoringHint: gddr6MonitoringHint$3,
	gddr6Off: gddr6Off$3,
	gddr6PatchButton: gddr6PatchButton$3,
	gddr6PatchConfirm: gddr6PatchConfirm$3,
	gddr6PatchInactive: gddr6PatchInactive$3,
	gddr6PatchOk: gddr6PatchOk$3,
	gddr6PatchTitle: gddr6PatchTitle$3,
	gddr6Patching: gddr6Patching$3,
	gddr6Unavailable: gddr6Unavailable$3,
	governor: governor$3,
	governorConflict: governorConflict$3,
	governorMissing: governorMissing$3,
	governorService: governorService$3,
	governorStopped: governorStopped$3,
	governorUnresponsive: governorUnresponsive$3,
	gpuAction: gpuAction$3,
	gpuActiveRange: gpuActiveRange$3,
	gpuBusyCause: gpuBusyCause$3,
	gpuBusyFailed: gpuBusyFailed$3,
	gpuBusyGuidance: gpuBusyGuidance$3,
	gpuCause: gpuCause$3,
	gpuConflictFailed: gpuConflictFailed$3,
	gpuDbusAction: gpuDbusAction$3,
	gpuDbusCause: gpuDbusCause$3,
	gpuDbusFailed: gpuDbusFailed$3,
	gpuDetails: gpuDetails$3,
	gpuFabricClock: gpuFabricClock$3,
	gpuLive: gpuLive$3,
	gpuMemoryClock: gpuMemoryClock$3,
	gpuOperationFailed: gpuOperationFailed$3,
	gpuRangeAction: gpuRangeAction$3,
	gpuRangeCause: gpuRangeCause$3,
	gpuRangeFailed: gpuRangeFailed$3,
	gpuResets: gpuResets$3,
	gpuResetsHint: gpuResetsHint$3,
	gpuResetsNone: gpuResetsNone$3,
	gpuServiceAction: gpuServiceAction$3,
	gpuServiceFailed: gpuServiceFailed$3,
	gpuSocClock: gpuSocClock$3,
	gpuValidatedRange: gpuValidatedRange$3,
	gpuVerifyFailed: gpuVerifyFailed$3,
	gpuVoltage: gpuVoltage$3,
	gpuVoltageFailed: gpuVoltageFailed$3,
	hardwareAction: hardwareAction$3,
	hardwareFailed: hardwareFailed$3,
	helperAction: helperAction$3,
	helperCause: helperCause$3,
	helperFailed: helperFailed$3,
	hide: hide$3,
	highFrequencyCyanOnly: highFrequencyCyanOnly$3,
	highFrequencyPoints: highFrequencyPoints$3,
	highFrequencyPointsHint: highFrequencyPointsHint$3,
	inputVoltage: inputVoltage$3,
	install: install$3,
	installExactProfile: installExactProfile$3,
	internalAction: internalAction$3,
	internalFailed: internalFailed$3,
	keep: keep$3,
	language: language$3,
	launchCoach: launchCoach$3,
	launchCoachHint: launchCoachHint$3,
	launchCoachNeedsProton: launchCoachNeedsProton$3,
	launchCoachNext: launchCoachNext$3,
	layoutGrid: layoutGrid$3,
	layoutList: layoutList$3,
	likelyCause: likelyCause$3,
	liveRoutingUnchanged: liveRoutingUnchanged$3,
	loadingCpu: loadingCpu$3,
	loadingGpu: loadingGpu$3,
	loadingTopology: loadingTopology$3,
	manualApplyWarning: manualApplyWarning$3,
	memory: memory$3,
	memoryAllocation: memoryAllocation$3,
	memoryAndVideo: memoryAndVideo$3,
	memoryBackingSwap: memoryBackingSwap$3,
	memoryFree: memoryFree$3,
	memoryMonitoring: memoryMonitoring$3,
	memoryVideo: memoryVideo$3,
	mode: mode$3,
	monitoring: monitoring$3,
	more: more$3,
	next: next$3,
	no: no$3,
	noResponseAction: noResponseAction$3,
	noResponseFailed: noResponseFailed$3,
	oberonBusy: oberonBusy$3,
	oberonIdle: oberonIdle$3,
	oberonReady: oberonReady$3,
	operationInProgress: operationInProgress$3,
	panelAppearance: panelAppearance$3,
	panelBack: panelBack$3,
	panelDefaultMonitor: panelDefaultMonitor$3,
	panelEntryView: panelEntryView$3,
	panelHome: panelHome$3,
	panelLastView: panelLastView$3,
	panelMemoryTimeout: panelMemoryTimeout$3,
	panelMinutesLeft: panelMinutesLeft$3,
	panelQuick: panelQuick$3,
	panelResetAppearance: panelResetAppearance$3,
	panelSelected: panelSelected$3,
	panelSensorGroup: panelSensorGroup$3,
	pending: pending$3,
	perGameProfiles: perGameProfiles$3,
	persistent: persistent$3,
	personalization: personalization$3,
	power: power$3,
	privilegeAction: privilegeAction$3,
	privilegeFailed: privilegeFailed$3,
	profileBalanced: profileBalanced$3,
	profileBenchmark: profileBenchmark$3,
	profileGaming: profileGaming$3,
	profileRecovery: profileRecovery$3,
	protocolAction: protocolAction$3,
	protocolCause: protocolCause$3,
	protocolFailed: protocolFailed$3,
	pythonAction: pythonAction$3,
	ramTotal: ramTotal$3,
	ramUsed: ramUsed$3,
	readOnly: readOnly$3,
	refreshInterval: refreshInterval$3,
	refreshIntervalHint: refreshIntervalHint$3,
	remove: remove$3,
	removeGame: removeGame$3,
	reportRecorded: reportRecorded$3,
	reportTarget: reportTarget$3,
	reportsClear: reportsClear$3,
	reportsEmpty: reportsEmpty$3,
	reportsSend: reportsSend$3,
	reportsSendAll: reportsSendAll$3,
	reportsSent: reportsSent$3,
	reportsTab: reportsTab$3,
	requestAction: requestAction$3,
	requestFailed: requestFailed$3,
	restartService: restartService$3,
	restore: restore$3,
	retryGuidance: retryGuidance$3,
	runAutomaticFirst: runAutomaticFirst$3,
	safeCuMinimum: safeCuMinimum$3,
	safeRange: safeRange$3,
	save: save$3,
	savedGames: savedGames$3,
	sensorInventory: sensorInventory$3,
	sensorLayout: sensorLayout$3,
	sensorReading: sensorReading$3,
	serviceNotInstalled: serviceNotInstalled$3,
	serviceRemovedBootProfile: serviceRemovedBootProfile$3,
	serviceRunningBoot: serviceRunningBoot$3,
	serviceRunningNoBoot: serviceRunningNoBoot$3,
	serviceStarting: serviceStarting$3,
	serviceStopped: serviceStopped$3,
	serviceStoppedBoot: serviceStoppedBoot$3,
	settingsTab: settingsTab$3,
	sleepActions: sleepActions$3,
	sleepDescPause: sleepDescPause$3,
	sleepDescS3: sleepDescS3$3,
	sleepDescS4: sleepDescS4$3,
	sleepDiskDesc: sleepDiskDesc$3,
	sleepDiskPlatform: sleepDiskPlatform$3,
	sleepDiskShutdown: sleepDiskShutdown$3,
	sleepDiskStorage: sleepDiskStorage$3,
	sleepEightCores: sleepEightCores$3,
	sleepHibernateDisk: sleepHibernateDisk$3,
	sleepHibernateNow: sleepHibernateNow$3,
	sleepHibernateStatus: sleepHibernateStatus$3,
	sleepInstallHint: sleepInstallHint$3,
	sleepInstant: sleepInstant$3,
	sleepLoading: sleepLoading$3,
	sleepMode: sleepMode$3,
	sleepModePause: sleepModePause$3,
	sleepModeS3: sleepModeS3$3,
	sleepModeS4: sleepModeS4$3,
	sleepModule: sleepModule$3,
	sleepNotInstalled: sleepNotInstalled$3,
	sleepNow: sleepNow$3,
	sleepOff: sleepOff$3,
	sleepPauseNow: sleepPauseNow$3,
	sleepPowerOff: sleepPowerOff$3,
	sleepReady: sleepReady$3,
	sleepRefresh: sleepRefresh$3,
	sleepResumeNow: sleepResumeNow$3,
	sleepShutdownDefault: sleepShutdownDefault$3,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$3,
	sleepShutdownWake: sleepShutdownWake$3,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$3,
	sleepStatus: sleepStatus$3,
	sleepTab: sleepTab$3,
	sleepThreads: sleepThreads$3,
	sleepTitle: sleepTitle$3,
	sleepUnlockedWarn: sleepUnlockedWarn$3,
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
	ttmAction: ttmAction$3,
	ttmApply: ttmApply$3,
	ttmApplyDescription: ttmApplyDescription$3,
	ttmCause: ttmCause$3,
	ttmFailed: ttmFailed$3,
	ttmGttOverride: ttmGttOverride$3,
	ttmHelp: ttmHelp$3,
	ttmKernelDefault: ttmKernelDefault$3,
	ttmLegacy: ttmLegacy$3,
	ttmLimit: ttmLimit$3,
	ttmNextBoot: ttmNextBoot$3,
	ttmNow: ttmNow$3,
	ttmReading: ttmReading$3,
	ttmSetElsewhere: ttmSetElsewhere$3,
	ttmSetElsewhereShort: ttmSetElsewhereShort$3,
	ttmTitle: ttmTitle$3,
	ttmUnavailable: ttmUnavailable$3,
	ttmVramPending: ttmVramPending$3,
	unavailable: unavailable$3,
	unchanged: unchanged$3,
	unknownCause: unknownCause$3,
	unlockFrequencies: unlockFrequencies$3,
	usage: usage$3,
	voltageApplyPoints: voltageApplyPoints$3,
	voltageConfirm: voltageConfirm$3,
	voltageCustom: voltageCustom$3,
	voltageDiscard: voltageDiscard$3,
	voltageGovernor: voltageGovernor$3,
	voltageHint: voltageHint$3,
	voltageLab: voltageLab$3,
	voltageNeedsCyan: voltageNeedsCyan$3,
	vramAction: vramAction$3,
	vramApply: vramApply$3,
	vramApplyDescription: vramApplyDescription$3,
	vramCurrentSize: vramCurrentSize$3,
	vramFailed: vramFailed$3,
	vramPartition: vramPartition$3,
	vramPending: vramPending$3,
	vramRebootRequired: vramRebootRequired$3,
	vramTtmConflict: vramTtmConflict$3,
	vramUnavailable: vramUnavailable$3,
	vrmUnavailable: vrmUnavailable$3,
	waitingForSample: waitingForSample$3,
	yes: yes$3
};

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
var backendFailed$2 = "O backend do plugin encontrou um erro inesperado.";
var board$2 = "Placa";
var boardSetup$2 = "Configuração da placa";
var bootAfterRestart$2 = "Aplica-se após reiniciar.";
var bootCh7218Fix$2 = "Corrigir tela preta no CH7218";
var bootCh7218Vrr$2 = "Forçar VRR no CH7218";
var bootCuWarning$2 = "Desative primeiro o serviço CU Live Manager. Use a opção somente se a placa estiver estável com 40 unidades de computação.";
var bootDisableHdmi21$2 = "Desativar HDMI 2.1 e DSC";
var bootDisableMitigations$2 = "Desativar mitigações de segurança da CPU";
var bootDisableRelink$2 = "Desativar recuperação de imagem";
var bootDisableSmt$2 = "Desativar SMT";
var bootDistro$2 = "Distribuição";
var bootDynamicUma$2 = "UMA dinâmica";
var bootDynamicUmaOptout$2 = "Desativar patch UMA dinâmica 512 MiB";
var bootExternal$2 = "Definido fora do Control Center";
var bootForceDsc$2 = "Forçar DSC no VMM7100";
var bootGddr6$2 = "Carregar o sensor GDDR6 na inicialização";
var bootGddr6Warning$2 = "O sensor GDDR6 compartilha a caixa de mensagens da SMU com o Cyan quando ele usa o modo SMU.";
var bootHdr10$2 = "Carga fixa HDR10+ (experimental)";
var bootHdrFormat$2 = "54 dígitos hexadecimais começando por 8b8490.";
var bootIntelIommu$2 = "Parâmetro Intel IOMMU (Anti-cheat / EAC)";
var bootIntelIommuWarning$2 = "Define intel_iommu=on na linha de comandos do kernel. O hardware AMD ignora este parâmetro, mas o Easy Anti-Cheat (como Fortnite) exige que esteja presente no arranque. A alteração aplica-se após reiniciar e pode ser restaurada no Control Center.";
var bootInvalidValue$2 = "Verifique o formato do parâmetro.";
var bootIommu$2 = "Modo IOMMU restrito (Anti-cheat / EAC)";
var bootIommuWarning$2 = "Define iommu.passthrough=0 na linha de comandos do kernel, exigido pelo Easy Anti-Cheat (como Fortnite) em Linux. Certifique-se de que a correção IOMMU de GPU de Ciphay está instalada para que a GPU da BC-250 permaneça em modo identity. A alteração aplica-se após reiniciar e pode ser restaurada no Control Center.";
var bootIsUnsupported$2 = "Indisponível no kernel atual";
var bootKexec$2 = "Desativar kexec no arranque (Anti-cheat / EAC)";
var bootKexecWarning$2 = "Define sysctl.kernel.kexec_load_disabled=1 na linha de comandos do kernel para que o kernel em execução não possa ser substituído via kexec. Exigido pelo Easy Anti-Cheat (como Fortnite) em Linux. A alteração aplica-se após reiniciar e pode ser restaurada a partir do Control Center.";
var bootLoader$2 = "Carregador de inicialização";
var bootLoading$2 = "Verificando opções de inicialização…";
var bootLockdown$2 = "Bloqueio do kernel · integrity (Anti-cheat / EAC)";
var bootLockdownWarning$2 = "Define lockdown=integrity na linha de comandos do kernel para bloquear modificações não assinadas no kernel, exigido pelo Easy Anti-Cheat (como Fortnite) em Linux. Nota: enquanto ativo, as escritas diretas com flashrom ficam bloqueadas até o desativar. A alteração aplica-se após reiniciar e pode ser restaurada no Control Center.";
var bootLsm$2 = "Pilha BPF LSM (Ubuntu 26.04 ou anterior · EAC)";
var bootLsmWarning$2 = "Define lsm=landlock,lockdown,yama,integrity,apparmor,bpf na linha de comandos do kernel. O Easy Anti-Cheat Linux v2 exige isto no Ubuntu 26.04 ou anterior em conjunto com lockdown=integrity, iommu.passthrough=0 e sysctl.kernel.kexec_load_disabled=1. A alteração aplica-se após reiniciar e pode ser restaurada no Control Center.";
var bootMastag$2 = "Opções do kernel de MastaG";
var bootMitigationsWarning$2 = "Desativar as mitigações reduz a proteção contra vulnerabilidades do processador.";
var bootMuteMessages$2 = "Ocultar mensagens de inicialização";
var bootNonHws$2 = "Usar o escalonador de GPU non-HWS";
var bootNvmePollQueues$2 = "Filas de sondagem NVMe (suspensão S3)";
var bootParameters$2 = "Parâmetros de inicialização";
var bootPendingRestart$2 = "Reinicialização pendente";
var bootRecheck$2 = "Atualizar opções de inicialização";
var bootRelink$2 = "Recuperar imagem na inicialização";
var bootRestoreDefault$2 = "Restaurar padrão";
var bootSmtLive$2 = "SMT agora (sessão atual)";
var bootSmtLiveNote$2 = "Alterna o multithreading simultâneo imediatamente sem reiniciar; repõe no próximo arranque.";
var bootSmuGuard$2 = "Proteger a SMU na inicialização";
var bootUnlockCu$2 = "Desbloquear 40 unidades de computação";
var bootUnsupported$2 = "Esta configuração não é compatível aqui. Consulte as opções de inicialização no modo Desktop.";
var bootWgpFormat$2 = "Quatro máscaras hexadecimais, por exemplo 0x1,0x1,0x1,0x1.";
var bootWgpMask$2 = "Máscara seletiva de CU";
var busyAction$2 = "Aguarde a conclusão da operação atual, atualize e tente novamente uma vez.";
var busyCause$2 = "Uma impressão anterior, fluxo de trabalho de desktop ou kit de ferramentas externo ainda mantém o bloqueio de hardware.";
var busyFailed$2 = "Outra operação BC250 ainda está em execução.";
var cancel$2 = "Cancelar";
var channel$2 = "Canal PWM";
var close$2 = "Dispensar";
var communityAppliedAll$2 = "As configurações da comunidade foram aplicadas a {game}.";
var communityAppliedLaunch$2 = "As opções de inicialização do Steam foram atualizadas para este jogo.";
var communityAppliedProton$2 = "O Proton foi definido como {tool}.";
var communityAppliedRadv$2 = "Regra do RADV ativa em ~/.drirc";
var communityApplyAll$2 = "Apply fix";
var communityApplyLaunch$2 = "Apply launch";
var communityApplyProton$2 = "Set Proton";
var communityBackToList$2 = "All games";
var communityFrameGen$2 = "Frame Gen";
var communityFrameGenOn$2 = "Ativada";
var communityMastagHint$2 = "O MastaG Proton aplica automaticamente as configurações correspondentes ao iniciar o jogo.";
var communityMastagTitle$2 = "Predefinição do MastaG Proton";
var communityModeAll$2 = "All";
var communityModeAuto$2 = "Auto";
var communityModeMatching$2 = "Match";
var communityModeOff$2 = "Off";
var communityNoCompatibleInstalled$2 = "Nenhum jogo instalado do Steam consta nos catálogos ainda.";
var communityOverlayChoice$2 = "Manter seleção da sobreposição";
var communityPresets$2 = "Community presets";
var communityPresetsEmpty$2 = "Nenhuma predefinição da comunidade encontrada para este jogo.";
var communityPresetsNotLoaded$2 = "Os catálogos ainda não foram baixados. Atualize-os para consultar os ajustes do MastaG e da comunidade.";
var communityPresetsPartial$2 = "Falha parcial na atualização: {sources}. Os dados em cache foram mantidos.";
var communityPresetsRefresh$2 = "Refresh catalogs";
var communityPresetsRefreshing$2 = "Refreshing…";
var communityPresetsUpdated$2 = "Catalogs updated.";
var communityRestore$2 = "Reset fix";
var communityRestored$2 = "Os ajustes da comunidade foram removidos deste jogo.";
var communitySelectInstalled$2 = "Jogos instalados compatíveis";
var communitySteamApiUnavailable$2 = "A interface do Steam não está disponível aqui. A regra do RADV foi salva. Aplique as opções do Steam no modo desktop.";
var communityUpscaler$2 = "Escalador";
var compatApply$2 = "Aplicar compatibilidade";
var compatConfirm$2 = "O Cyan reinicia para aplicar isto. Se ele estava respondendo, a sua faixa de frequência atual é restaurada.";
var compatFixFrequency$2 = "Corrigir frequências";
var compatFixMetrics$2 = "Corrigir métricas";
var compatHint$2 = "Só toque nisto se as leituras acima parecerem erradas.";
var compatNeedsCyan$2 = "Instale o Cyan (ou pare o Oberon) no Modo Desktop para alterar isto.";
var compatProcessWarning$2 = "A leitura process percorre cada ficheiro aberto de cada programa. Com um jogo aberto, o Cyan deixa de responder: a gama, os pontos +2000 MHz e o laboratório de tensão deixam de funcionar até o jogo fechar. busy-flag é a predefinição.";
var compatSetMethod$2 = "Método do governor";
var compatStaged$2 = "O Cyan não está em execução: a alteração é guardada e o Cyan reinicia com ela (se estiver ativado) ou usa-a no próximo arranque.";
var compatTemperature$2 = "Leitura de temperatura";
var compatTitle$2 = "Compatibilidade";
var compatUsage$2 = "Leitura de uso";
var compute$2 = "UNIDADES DE COMPUTAÇÃO";
var contextAction$2 = "Use o BC250 Control Center no modo Desktop neste sistema.";
var contextFailed$2 = "Este sistema não pode executar o acesso rápido.";
var controller$2 = "Controlador";
var copied$2 = "Detalhes copiados";
var copyDetails$2 = "Copiar detalhes";
var copyFailed$2 = "Copiar não está disponível aqui";
var couchApply$2 = "Aplicar perfil";
var couchMemoryTitle$2 = "Perfis de memória do Couch 250";
var couchRestore$2 = "Restaurar configurações anteriores";
var cpuApplyAuto$2 = "Aplicar OC · escala automática";
var cpuApplyManual$2 = "Aplicar OC · escala manual";
var cpuApplying$2 = "Aplicando overclock de CPU";
var cpuCause$2 = "O detector, a dependência de estresse, o auxiliar SMU ou o perfil selecionado não foram concluídos com segurança.";
var cpuCoreLabel$2 = "Núcleo";
var cpuCoreLocked$2 = "Bloqueado";
var cpuCoresSummary$2 = "{active}/{total} núcleos · {threads} threads";
var cpuDetectHelp$2 = "Calibra sob carga e aplica o resultado exato";
var cpuDetected$2 = "Configuração detectada";
var cpuEstimatedVid$2 = "VID estimado";
var cpuFrequency$2 = "Frequência-alvo";
var cpuGuidance$2 = "Revise o perfil validado no modo Desktop.";
var cpuHelperUnavailable$2 = "O auxiliar CPU protegido não está disponível.";
var cpuLiveClock$2 = "Frequência ao vivo";
var cpuManual$2 = "Escala manual";
var cpuManualHelp$2 = "Requer detecção automática nesta frequência";
var cpuModeBoot$2 = "Serviço de arranque";
var cpuMonitorApplying$2 = "Aguarde: o overclock da CPU a {target} MHz está a ser aplicado e testado. Vigie as temperaturas enquanto decorre.";
var cpuNeedsDetection$2 = "Execute a detecção temporária antes de aplicar ou salvar um perfil.";
var cpuNow$2 = "Frequência atual";
var cpuOcTitle$2 = "Overclock";
var cpuOnBoot$2 = "Aplicado no arranque";
var cpuOperationFailed$2 = "A operação CPU falhou.";
var cpuPleaseWait$2 = "Aguarde · o teste está em execução";
var cpuPresetBoardAverage$2 = "Placa média";
var cpuPresetMidPoint$2 = "Ponto médio";
var cpuPresetSafeMaximum$2 = "Máximo seguro";
var cpuScale$2 = "Escala SMU";
var cpuServiceAction$2 = "Instale-o somente depois que o perfil exato passar no teste ao vivo nesta inicialização.";
var cpuServiceFailed$2 = "O serviço de inicialização da CPU não mudou.";
var cpuStatusUnavailable$2 = "O estado protegido da CPU não pôde ser lido.";
var cpuTarget$2 = "Alvo";
var cpuTemperature$2 = "Temperatura";
var cpuThermalLimit$2 = "Limite térmico";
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
var cuKernelAction$2 = "Desative o desbloqueio de CU do kernel no modo Desktop para alterar o roteamento aqui.";
var cuKernelFailed$2 = "O kernel gerencia as Compute Units.";
var cuKernelManaged$2 = "O kernel BC-250 gere as Compute Units (bc250_cc_write_mode=3) e desbloqueou-as todas no arranque. Este separador é só de leitura; desative o desbloqueio pelo kernel no Modo Desktop para alterar o encaminhamento.";
var cuOperationFailed$2 = "A operação CU falhou.";
var current$2 = "ATUAL";
var desktopCode$2 = "Código do Desktop";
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
var exitStatus$2 = "Código de saída";
var external$2 = "Topologia alterada fora do Acesso Rápido.";
var fan$2 = "VENTILADOR";
var fanBalanced$2 = "Equilibrado";
var fanBoost$2 = "Intenso";
var fanCause$2 = "O driver NCT, a rota hwmon, o canal PWM ou a leitura de gravação não estão disponíveis.";
var fanCurvePoints$2 = "Curva · {count} pontos";
var fanDeckyOverride$2 = "Controle temporário do Decky";
var fanDesktopControl$2 = "Controle da área de trabalho";
var fanDesktopOverride$2 = "Alteração manual no desktop";
var fanDesktopPresets$2 = "Perfis do desktop";
var fanExternalAction$2 = "Primeiro retome o controle na página Ventoinhas do Desktop.";
var fanExternalFailed$2 = "A ventoinha foi entregue a outro programa.";
var fanGuidance$2 = "Retorne o canal para Automático e tente novamente.";
var fanHottest$2 = "Sensor mais quente";
var fanLivePresets$2 = "Perfis temporários";
var fanManualControl$2 = "Controle manual por PWM";
var fanManualShort$2 = "PWM manual";
var fanModeCurve$2 = "Curva";
var fanModeFirmware$2 = "BIOS";
var fanModeFixed$2 = "Fixa";
var fanModeMix$2 = "Mistura";
var fanOperationFailed$2 = "A operação do ventilador falhou.";
var fanOverview$2 = "Visão geral";
var fanPresets$2 = "Predefinições";
var fanPresetsHint$2 = "Cada predefinição ajusta em conjunto as ventoinhas do sistema ativas, nunca PWM2 nem um conector marcado como bomba. As velocidades começam em 20 %.";
var fanPump$2 = "Bomba";
var fanPumpFloor$2 = "Este conector aciona uma bomba: nunca desce abaixo de 30 %.";
var fanPwmChannel$2 = "Conectores de ventoinha";
var fanQuiet$2 = "Silencioso";
var fanResume$2 = "Retomar serviço de ventoinhas";
var fanRpmObserved$2 = "RPM observadas";
var fanServiceDrives$2 = "O serviço de ventoinhas do ambiente de trabalho controla este conector. Uma velocidade definida aqui pausa-o até o retomares.";
var fanSharedFloor$2 = "O Decky usa no mínimo 20% nos perfis de velocidade fixa.";
var fanStopped$2 = "Ventoinha parada";
var fanUnverified$2 = "fiação não verificada";
var fanWiring$2 = "PWM 2 é o canal padrão; confirme a fiação da bomba/ventilador antes de aplicar uma velocidade manual.";
var fans$2 = "Ventiladores";
var gameCommunity$2 = "Comunidade";
var gameCpuNote$2 = "A CPU mantém o ajuste atual: o overclock só é confiável depois de um teste de estresse, que não pode rodar toda vez que um jogo abre.";
var gameCurrent$2 = "Em jogo";
var gameNoProfile$2 = "Sem perfil: usa as configurações atuais";
var gameNotRunning$2 = "Abra um jogo para atribuir a ele um perfil próprio de GPU e ventiladores.";
var gameProfileActive$2 = "ATIVO";
var gameProfileApplied$2 = "Perfil do jogo aplicado";
var gameProfileNotApplied$2 = "O perfil do jogo não foi aplicado";
var gameProfileRestored$2 = "As configurações anteriores foram restauradas";
var gameProfileSave$2 = "Salvar para este jogo";
var gameProfilesAction$2 = "Remova um jogo que você não joga mais e salve novamente.";
var gameProfilesFailed$2 = "O perfil por jogo não foi salvo.";
var gameSavedShort$2 = "Salvos";
var gamesEmpty$2 = "Nenhum jogo salvo ainda.";
var gddr6Action$2 = "Ele precisa do firmware P3.0 e de um governador da GPU que já terminou de iniciar.";
var gddr6Failed$2 = "O patch de temperatura GDDR6 não foi aplicado.";
var gddr6LiveButton$2 = "Monitorizar em direto";
var gddr6LiveLeft$2 = "Em direto · faltam {minutes} min";
var gddr6Monitoring$2 = "Monitorização da GDDR6";
var gddr6MonitoringHint$2 = "Lê a temperatura de cada chip de memória através da SMU enquanto estiver ligada, 10 minutos no máximo; depois desliga-se sozinha, como na app de desktop. A SMU é partilhada com o governor da GPU e o overclock da CPU.";
var gddr6Off$2 = "Monitorização desligada";
var gddr6PatchButton$2 = "Aplicar patch GDDR6 (este arranque)";
var gddr6PatchConfirm$2 = "Escreve na SMU o patch revisto do bc250-memory-temperature para ler as temperaturas da memória, até ao próximo reinício. É engenharia inversa e, segundo o próprio autor, não está totalmente verificado: um estado errado pode perturbar o tráfego da GDDR6 e causar instabilidade ou um bloqueio. Só para firmware P3.0; espera se o governor da GPU estiver a arrancar.";
var gddr6PatchInactive$2 = "O patch GDDR6 não está aplicado neste arranque.";
var gddr6PatchOk$2 = "Aplicar patch";
var gddr6PatchTitle$2 = "Aplicar o patch de temperatura GDDR6?";
var gddr6Patching$2 = "A aplicar o patch GDDR6…";
var gddr6Unavailable$2 = "Não detectado · aplique primeiro o patch SMU no modo Desktop.";
var governor$2 = "Governador";
var governorConflict$2 = "Cyan e Oberon estão ambos ativos. Pare um no modo Desktop.";
var governorMissing$2 = "Habilite Cyan ou Oberon no modo Desktop.";
var governorService$2 = "Serviço do governador";
var governorStopped$2 = "O serviço do governor não está em execução. Use Ativar serviço abaixo.";
var governorUnresponsive$2 = "O Cyan não responde (a leitura de uso \"process\" bloqueia-o com um jogo aberto). Os controlos de intervalo vão falhar até responder; mude a Leitura de uso para busy-flag.";
var gpuAction$2 = "Atualize o status da GPU e verifique o governador ativo no modo Desktop.";
var gpuActiveRange$2 = "Intervalo ativo";
var gpuBusyCause$2 = "A GPU não está no estado inativo necessário para esta alteração do Oberon.";
var gpuBusyFailed$2 = "A GPU não está ociosa.";
var gpuBusyGuidance$2 = "Aguarde até que a GPU retorne a 1000 MHz e tente novamente.";
var gpuCause$2 = "O governador ativo ou o estado do hardware ativo não verificou a alteração solicitada.";
var gpuConflictFailed$2 = "Cyan e Oberon estão ativos ao mesmo tempo.";
var gpuDbusAction$2 = "No modo Desktop, mantenha um governador ativo e espere que D-Bus mostre Connected.";
var gpuDbusCause$2 = "Cyan está parado, ainda iniciando, configurado incorretamente ou em conflito com Oberon.";
var gpuDbusFailed$2 = "Os controles reguladores da GPU não estão prontos.";
var gpuDetails$2 = "Detalhes";
var gpuFabricClock$2 = "Relógio do fabric";
var gpuLive$2 = "GPU ativa";
var gpuMemoryClock$2 = "Relógio da memória";
var gpuOperationFailed$2 = "A operação GPU falhou.";
var gpuRangeAction$2 = "Atualize e escolha um dos perfis GPU ou pontos seguros exibidos atualmente.";
var gpuRangeCause$2 = "O ponto solicitado está fora da tabela segura informada pelo governador ativo.";
var gpuRangeFailed$2 = "O intervalo de GPU selecionado não é suportado agora.";
var gpuResets$2 = "Reinícios da GPU";
var gpuResetsHint$2 = "O registo do kernel mostra que a GPU bloqueou desde que o sistema arrancou. Os detalhes estão em GPU › Detalhes.";
var gpuResetsNone$2 = "Nenhum desde o arranque";
var gpuServiceAction$2 = "No modo Desktop, mantenha apenas um governador ativado e verifique o estado do serviço.";
var gpuServiceFailed$2 = "O serviço do governador da GPU não mudou.";
var gpuSocClock$2 = "Relógio do SoC";
var gpuValidatedRange$2 = "Intervalo validado";
var gpuVerifyFailed$2 = "A GPU não confirmou a alteração.";
var gpuVoltage$2 = "Voltagem";
var gpuVoltageFailed$2 = "A curva de tensão da GPU não foi alterada.";
var hardwareAction$2 = "Reinicie com o kernel BC250 e verifique se a GPU (1002:13fe) aparece.";
var hardwareFailed$2 = "O hardware BC-250 não foi detectado.";
var helperAction$2 = "Reinstale o BC250 Control Center no modo Desktop e repare o acesso rápido.";
var helperCause$2 = "O auxiliar está ausente, possui propriedade raiz incorreta ou pode ser modificado por outro usuário.";
var helperFailed$2 = "O auxiliar BC250 protegido está ausente ou não é seguro.";
var hide$2 = "Ocultar detalhes";
var highFrequencyCyanOnly$2 = "Disponível apenas com o governor Cyan ativo.";
var highFrequencyPoints$2 = "Pontos TOML acima de 2000 MHz";
var highFrequencyPointsHint$2 = "Experimental. Não garante estabilidade e pode travar a tela ou o sistema. Isso só edita o arquivo TOML; não altera o intervalo de GPU ao vivo.";
var inputVoltage$2 = "Entrada";
var install$2 = "Instalar serviço";
var installExactProfile$2 = "Somente o perfil exato aplicado e verificado durante esta inicialização será instalado.";
var internalAction$2 = "Tente mais uma vez; se repetir, copie os detalhes para o suporte.";
var internalFailed$2 = "O auxiliar parou inesperadamente.";
var keep$2 = "Mantenha a meta";
var language$2 = "Idioma";
var launchCoach$2 = "Assistente da primeira execução";
var launchCoachHint$2 = "Oferece a configuração de um jogo compatível na primeira vez que é iniciado.";
var launchCoachNeedsProton$2 = "Escolha um Proton do MastaG instalado para usar estas opções gráficas.";
var launchCoachNext$2 = "As configurações salvas são aplicadas na próxima vez que o jogo for iniciado.";
var layoutGrid$2 = "Grade";
var layoutList$2 = "Lista";
var likelyCause$2 = "Causa provável";
var liveRoutingUnchanged$2 = "O roteamento ao vivo não será alterado.";
var loadingCpu$2 = "Lendo auxiliar de CPU e telemetria…";
var loadingGpu$2 = "Lendo status da GPU…";
var loadingTopology$2 = "Lendo a topologia WGP…";
var manualApplyWarning$2 = "Testado sob stress como no desktop: passos de 100 MHz até à frequência detetada com esta escala fixa (cerca de 1–2 min). Se um passo falhar, o perfil detetado é reposto. Vigie a temperatura antes de instalar o serviço.";
var memory$2 = "MEMÓRIA";
var memoryAllocation$2 = "Alocação";
var memoryAndVideo$2 = "Memória e vídeo";
var memoryBackingSwap$2 = "Swap em disco";
var memoryFree$2 = "Disponível";
var memoryMonitoring$2 = "Monitorização da memória";
var memoryVideo$2 = "Gráficos";
var mode$2 = "Modo";
var monitoring$2 = "Monitoramento";
var more$2 = "Mais frequências";
var next$2 = "Próxima etapa";
var no$2 = "Não";
var noResponseAction$2 = "Feche e reabra o acesso rápido; se repetir, reinicie o Decky Loader.";
var noResponseFailed$2 = "O backend do plugin não respondeu.";
var oberonBusy$2 = "Aguarde até que a GPU retorne a 1000 MHz";
var oberonIdle$2 = "Apenas alterações inativas";
var oberonReady$2 = "Pronto para mudar";
var operationInProgress$2 = "Uma operação está em andamento; o status de GPU/CU volta quando terminar.";
var panelAppearance$2 = "Aparência";
var panelBack$2 = "Voltar";
var panelDefaultMonitor$2 = "Grupo de sensores padrão";
var panelEntryView$2 = "Abrir o acesso rápido em";
var panelHome$2 = "Menu principal";
var panelLastView$2 = "Última página";
var panelMemoryTimeout$2 = "Duração da leitura GDDR6";
var panelMinutesLeft$2 = "Restam {minutes} min";
var panelQuick$2 = "Acesso rápido";
var panelResetAppearance$2 = "Redefinir aparência";
var panelSelected$2 = "Selecionado";
var panelSensorGroup$2 = "Grupo de sensores";
var pending$2 = "pendente";
var perGameProfiles$2 = "Perfis por jogo";
var persistent$2 = "Persistente";
var personalization$2 = "Personalização";
var power$2 = "ENERGIA";
var privilegeAction$2 = "Reinicie o Decky Loader; se repetir, reinstale o acesso rápido no modo Desktop.";
var privilegeFailed$2 = "O acesso rápido não está sendo executado com permissões de root.";
var profileBalanced$2 = "Equilibrado";
var profileBenchmark$2 = "Benchmark";
var profileGaming$2 = "Jogos";
var profileRecovery$2 = "Recuperação";
var protocolAction$2 = "Repare o acesso rápido no modo desktop e reinicie o Decky Loader.";
var protocolCause$2 = "Apenas parte do BC250 Control Center foi atualizada ou Decky manteve um processo de plugin mais antigo em execução.";
var protocolFailed$2 = "O Acesso Rápido e seu auxiliar são versões diferentes.";
var pythonAction$2 = "O auxiliar precisa do Python 3.11 ou mais recente; atualize o sistema e reinstale no modo Desktop.";
var ramTotal$2 = "RAM total";
var ramUsed$2 = "RAM usada";
var readOnly$2 = "somente leitura";
var refreshInterval$2 = "Intervalo de atualização";
var refreshIntervalHint$2 = "Controla a frequência de atualização da aba Monitorização e dos sensores GDDR6. Não afeta a velocidade ao aplicar uma mudança.";
var remove$2 = "Remover serviço";
var removeGame$2 = "Remover";
var reportRecorded$2 = "Registado em";
var reportTarget$2 = "Ação / destino";
var reportsClear$2 = "Limpar";
var reportsEmpty$2 = "Nenhum erro registrado.";
var reportsSend$2 = "Enviar relatório";
var reportsSendAll$2 = "Enviar todos";
var reportsSent$2 = "Relatório enviado: {id}";
var reportsTab$2 = "Relatórios";
var requestAction$2 = "Feche e reabra o acesso rápido e escolha um dos valores exibidos.";
var requestFailed$2 = "O painel pediu um valor que não é oferecido.";
var restartService$2 = "Reiniciar serviço";
var restore$2 = "Restaurar estado ativo";
var retryGuidance$2 = "Aguarde alguns segundos e tente novamente.";
var runAutomaticFirst$2 = "Execute a escala automática primeiro";
var safeCuMinimum$2 = "O Acesso Rápido mantém um mínimo seguro de 24 CU.";
var safeRange$2 = "intervalo validado";
var save$2 = "Salvar seleção";
var savedGames$2 = "Jogos salvos";
var sensorInventory$2 = "Inventário de sensores do kernel";
var sensorLayout$2 = "Layout dos sensores";
var sensorReading$2 = "Lendo sensores…";
var serviceNotInstalled$2 = "Nenhum serviço de governador está instalado. Prepare um no modo Desktop.";
var serviceRemovedBootProfile$2 = "O serviço é removido; o perfil detectado permanece disponível durante esta inicialização.";
var serviceRunningBoot$2 = "Em execução · inicia com o sistema";
var serviceRunningNoBoot$2 = "Em execução · não inicia com o sistema";
var serviceStarting$2 = "A iniciar ou a falhar ao iniciar · a tentar de novo";
var serviceStopped$2 = "Parado · desativado na inicialização";
var serviceStoppedBoot$2 = "Parado · ativo na inicialização";
var settingsTab$2 = "Configurações";
var sleepActions$2 = "AÇÕES RÁPIDAS";
var sleepDescPause$2 = "Pausa rápida: congela o jogo (SIGSTOP), silencia o áudio, coloca a TV em modo de espera e reduz a rotação das ventoinhas (proteção a 65 °C). Retomada imediata com todos os núcleos.";
var sleepDescS3$2 = "ACPI S3 (~10 W): suspende em menos de 1 s e retoma em cerca de 6–15 s. Mantém o jogo e a sessão ativos.";
var sleepDescS4$2 = "Hibernação S4 (~5,5 W): salva a RAM no disco e desliga. Mantém todos os núcleos desbloqueados.";
var sleepDiskDesc$2 = "Selecione «Desligar» se o modo «Plataforma» do ACPI mantiver as ventoinhas ou os LEDs ligados após hibernar.";
var sleepDiskPlatform$2 = "Plataforma";
var sleepDiskShutdown$2 = "Desligar";
var sleepDiskStorage$2 = "Em disco";
var sleepEightCores$2 = "8 núcleos";
var sleepHibernateDisk$2 = "DESLIGAMENTO DA HIBERNAÇÃO S4";
var sleepHibernateNow$2 = "Hibernar (S4)";
var sleepHibernateStatus$2 = "Hibernação S4";
var sleepInstallHint$2 = "Instale em BC250 Control Center → Configurações adicionais → Compatibilidade → Sistema.";
var sleepInstant$2 = "Imediata";
var sleepLoading$2 = "Verificando a suspensão…";
var sleepMode$2 = "MODO DO BOTÃO SUSPENDER";
var sleepModePause$2 = "Pausa";
var sleepModeS3$2 = "S3";
var sleepModeS4$2 = "S4";
var sleepModule$2 = "Módulo bc250_pm";
var sleepNotInstalled$2 = "Nenhum provedor de suspensão instalado";
var sleepNow$2 = "Suspender";
var sleepOff$2 = "Inativo";
var sleepPauseNow$2 = "Pausa rápida";
var sleepPowerOff$2 = "COMPORTAMENTO AO DESLIGAR";
var sleepReady$2 = "Pronto";
var sleepRefresh$2 = "Atualizar estado";
var sleepResumeNow$2 = "Retomar pausa";
var sleepShutdownDefault$2 = "Normal";
var sleepShutdownDefaultDesc$2 = "Desligamento S5 padrão com ativação por GPE desabilitada para evitar que a placa ligue sozinha.";
var sleepShutdownWake$2 = "Ativação por USB";
var sleepShutdownWakeDesc$2 = "Usa S4 com zram (~5 W). É possível ligar a placa com um controle com fio ou um receptor de 2,4 GHz em uma porta azul USB 3.0.";
var sleepStatus$2 = "ESTADO DA INICIALIZAÇÃO";
var sleepTab$2 = "Suspensão";
var sleepThreads$2 = "Threads da CPU";
var sleepTitle$2 = "SUSPENSÃO NATIVA";
var sleepUnlockedWarn$2 = "Com 8 núcleos desbloqueados, o S3 retoma com 6 até o próximo reinício. Use S4 ou Pausa rápida para manter os 8.";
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
var ttmAction$2 = "Leia o motivo em Limite de memória da GPU e tente de novo quando o carregador de inicialização ou o rpm-ostree estiver livre.";
var ttmApply$2 = "Aplicar limite";
var ttmApplyDescription$2 = "Salvo como argumento de inicialização do kernel, o mesmo que o aplicativo de desktop usa. No Bazzite, o rpm-ostree cria uma nova implantação, o que pode levar um minuto.";
var ttmCause$2 = "Este sistema não consegue manter o argumento de inicialização, outra ferramenta já definiu o limite, ou o carregador de inicialização ou o rpm-ostree recusou a alteração.";
var ttmFailed$2 = "Não foi possível alterar o limite de memória da GPU.";
var ttmGttOverride$2 = "amdgpu.gttsize={value} está definido e substitui este limite; remova-o primeiro.";
var ttmHelp$2 = "Quanta memória do sistema a GPU pode usar além da VRAM (GTT). Jogos que esgotam a VRAM passam a usá-la.";
var ttmKernelDefault$2 = "Padrão do kernel";
var ttmLegacy$2 = "Uma versão anterior do Control Center reaplica um limite a cada inicialização; aplique ou restaure uma vez para movê-lo para o argumento de inicialização.";
var ttmLimit$2 = "Limite de TTM";
var ttmNextBoot$2 = "Próxima inicialização";
var ttmNow$2 = "GTT agora";
var ttmReading$2 = "Lendo o limite de memória da GPU…";
var ttmSetElsewhere$2 = "Este limite foi definido fora do Control Center e fica como está.";
var ttmSetElsewhereShort$2 = "definido por outro";
var ttmTitle$2 = "LIMITE DE MEMÓRIA DA GPU";
var ttmUnavailable$2 = "O limite de memória da GPU não pode ser definido neste sistema.";
var ttmVramPending$2 = "Há um novo tamanho de VRAM pendente: a próxima inicialização terá {size} de memória do sistema, então limites maiores não são oferecidos.";
var unavailable$2 = "indisponível";
var unchanged$2 = "Sem alteração";
var unknownCause$2 = "O Acesso Rápido recebeu uma falha que ainda não corresponde a um componente conhecido.";
var unlockFrequencies$2 = "Desbloquear frequências";
var usage$2 = "Uso";
var voltageApplyPoints$2 = "Aplicar pontos";
var voltageConfirm$2 = "O governador Cyan reinicia para ler a nova curva e depois o seu intervalo de frequência atual é restaurado. Teste a estabilidade antes de confiar nela.";
var voltageCustom$2 = "Personalizado";
var voltageDiscard$2 = "Descartar";
var voltageGovernor$2 = "Governor";
var voltageHint$2 = "Só acrescenta tensão aos pontos a partir de 2000 MHz. Abaixo, ajuste um ponto em passos de 5 mV; o valor do governador é o mínimo.";
var voltageLab$2 = "Laboratório de tensão";
var voltageNeedsCyan$2 = "Inicie o governador Cyan para alterar a curva de tensão.";
var vramAction$2 = "Escolha um dos tamanhos oferecidos; se repetir, aplique-o no modo Desktop.";
var vramApply$2 = "Aplicar VRAM";
var vramApplyDescription$2 = "Grava a alocação de VRAM diretamente na CMOS. A velocidade do clock e os tempos de memória não são alterados.";
var vramCurrentSize$2 = "Tamanho atual";
var vramFailed$2 = "Não foi possível alterar o tamanho da VRAM.";
var vramPartition$2 = "PARTIÇÃO DE VRAM";
var vramPending$2 = "Alteração pendente";
var vramRebootRequired$2 = "Aplicado após a próxima reinicialização.";
var vramTtmConflict$2 = "O limite de memória da GPU definido para a próxima inicialização ({limit}) é maior que os {size} de memória do sistema que este tamanho de VRAM deixa. Reduza o limite depois.";
var vramUnavailable$2 = "O particionamento de VRAM não está disponível neste sistema.";
var vrmUnavailable$2 = "Não detectado · consulte o guia do sensor de alimentação.";
var waitingForSample$2 = "Aguardando leitura";
var yes$2 = "Sim";
var pt = {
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
	backendFailed: backendFailed$2,
	board: board$2,
	boardSetup: boardSetup$2,
	bootAfterRestart: bootAfterRestart$2,
	bootCh7218Fix: bootCh7218Fix$2,
	bootCh7218Vrr: bootCh7218Vrr$2,
	bootCuWarning: bootCuWarning$2,
	bootDisableHdmi21: bootDisableHdmi21$2,
	bootDisableMitigations: bootDisableMitigations$2,
	bootDisableRelink: bootDisableRelink$2,
	bootDisableSmt: bootDisableSmt$2,
	bootDistro: bootDistro$2,
	bootDynamicUma: bootDynamicUma$2,
	bootDynamicUmaOptout: bootDynamicUmaOptout$2,
	bootExternal: bootExternal$2,
	bootForceDsc: bootForceDsc$2,
	bootGddr6: bootGddr6$2,
	bootGddr6Warning: bootGddr6Warning$2,
	bootHdr10: bootHdr10$2,
	bootHdrFormat: bootHdrFormat$2,
	bootIntelIommu: bootIntelIommu$2,
	bootIntelIommuWarning: bootIntelIommuWarning$2,
	bootInvalidValue: bootInvalidValue$2,
	bootIommu: bootIommu$2,
	bootIommuWarning: bootIommuWarning$2,
	bootIsUnsupported: bootIsUnsupported$2,
	bootKexec: bootKexec$2,
	bootKexecWarning: bootKexecWarning$2,
	bootLoader: bootLoader$2,
	bootLoading: bootLoading$2,
	bootLockdown: bootLockdown$2,
	bootLockdownWarning: bootLockdownWarning$2,
	bootLsm: bootLsm$2,
	bootLsmWarning: bootLsmWarning$2,
	bootMastag: bootMastag$2,
	bootMitigationsWarning: bootMitigationsWarning$2,
	bootMuteMessages: bootMuteMessages$2,
	bootNonHws: bootNonHws$2,
	bootNvmePollQueues: bootNvmePollQueues$2,
	bootParameters: bootParameters$2,
	bootPendingRestart: bootPendingRestart$2,
	bootRecheck: bootRecheck$2,
	bootRelink: bootRelink$2,
	bootRestoreDefault: bootRestoreDefault$2,
	bootSmtLive: bootSmtLive$2,
	bootSmtLiveNote: bootSmtLiveNote$2,
	bootSmuGuard: bootSmuGuard$2,
	bootUnlockCu: bootUnlockCu$2,
	bootUnsupported: bootUnsupported$2,
	bootWgpFormat: bootWgpFormat$2,
	bootWgpMask: bootWgpMask$2,
	busyAction: busyAction$2,
	busyCause: busyCause$2,
	busyFailed: busyFailed$2,
	cancel: cancel$2,
	channel: channel$2,
	close: close$2,
	communityAppliedAll: communityAppliedAll$2,
	communityAppliedLaunch: communityAppliedLaunch$2,
	communityAppliedProton: communityAppliedProton$2,
	communityAppliedRadv: communityAppliedRadv$2,
	communityApplyAll: communityApplyAll$2,
	communityApplyLaunch: communityApplyLaunch$2,
	communityApplyProton: communityApplyProton$2,
	communityBackToList: communityBackToList$2,
	communityFrameGen: communityFrameGen$2,
	communityFrameGenOn: communityFrameGenOn$2,
	communityMastagHint: communityMastagHint$2,
	communityMastagTitle: communityMastagTitle$2,
	communityModeAll: communityModeAll$2,
	communityModeAuto: communityModeAuto$2,
	communityModeMatching: communityModeMatching$2,
	communityModeOff: communityModeOff$2,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled$2,
	communityOverlayChoice: communityOverlayChoice$2,
	communityPresets: communityPresets$2,
	communityPresetsEmpty: communityPresetsEmpty$2,
	communityPresetsNotLoaded: communityPresetsNotLoaded$2,
	communityPresetsPartial: communityPresetsPartial$2,
	communityPresetsRefresh: communityPresetsRefresh$2,
	communityPresetsRefreshing: communityPresetsRefreshing$2,
	communityPresetsUpdated: communityPresetsUpdated$2,
	communityRestore: communityRestore$2,
	communityRestored: communityRestored$2,
	communitySelectInstalled: communitySelectInstalled$2,
	communitySteamApiUnavailable: communitySteamApiUnavailable$2,
	communityUpscaler: communityUpscaler$2,
	compatApply: compatApply$2,
	compatConfirm: compatConfirm$2,
	compatFixFrequency: compatFixFrequency$2,
	compatFixMetrics: compatFixMetrics$2,
	compatHint: compatHint$2,
	compatNeedsCyan: compatNeedsCyan$2,
	compatProcessWarning: compatProcessWarning$2,
	compatSetMethod: compatSetMethod$2,
	compatStaged: compatStaged$2,
	compatTemperature: compatTemperature$2,
	compatTitle: compatTitle$2,
	compatUsage: compatUsage$2,
	compute: compute$2,
	contextAction: contextAction$2,
	contextFailed: contextFailed$2,
	controller: controller$2,
	copied: copied$2,
	copyDetails: copyDetails$2,
	copyFailed: copyFailed$2,
	couchApply: couchApply$2,
	couchMemoryTitle: couchMemoryTitle$2,
	couchRestore: couchRestore$2,
	cpuApplyAuto: cpuApplyAuto$2,
	cpuApplyManual: cpuApplyManual$2,
	cpuApplying: cpuApplying$2,
	cpuCause: cpuCause$2,
	cpuCoreLabel: cpuCoreLabel$2,
	cpuCoreLocked: cpuCoreLocked$2,
	cpuCoresSummary: cpuCoresSummary$2,
	cpuDetectHelp: cpuDetectHelp$2,
	cpuDetected: cpuDetected$2,
	cpuEstimatedVid: cpuEstimatedVid$2,
	cpuFrequency: cpuFrequency$2,
	cpuGuidance: cpuGuidance$2,
	cpuHelperUnavailable: cpuHelperUnavailable$2,
	cpuLiveClock: cpuLiveClock$2,
	cpuManual: cpuManual$2,
	cpuManualHelp: cpuManualHelp$2,
	cpuModeBoot: cpuModeBoot$2,
	cpuMonitorApplying: cpuMonitorApplying$2,
	cpuNeedsDetection: cpuNeedsDetection$2,
	cpuNow: cpuNow$2,
	cpuOcTitle: cpuOcTitle$2,
	cpuOnBoot: cpuOnBoot$2,
	cpuOperationFailed: cpuOperationFailed$2,
	cpuPleaseWait: cpuPleaseWait$2,
	cpuPresetBoardAverage: cpuPresetBoardAverage$2,
	cpuPresetMidPoint: cpuPresetMidPoint$2,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$2,
	cpuScale: cpuScale$2,
	cpuServiceAction: cpuServiceAction$2,
	cpuServiceFailed: cpuServiceFailed$2,
	cpuStatusUnavailable: cpuStatusUnavailable$2,
	cpuTarget: cpuTarget$2,
	cpuTemperature: cpuTemperature$2,
	cpuThermalLimit: cpuThermalLimit$2,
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
	cuKernelAction: cuKernelAction$2,
	cuKernelFailed: cuKernelFailed$2,
	cuKernelManaged: cuKernelManaged$2,
	cuOperationFailed: cuOperationFailed$2,
	current: current$2,
	desktopCode: desktopCode$2,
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
	exitStatus: exitStatus$2,
	external: external$2,
	fan: fan$2,
	fanBalanced: fanBalanced$2,
	fanBoost: fanBoost$2,
	fanCause: fanCause$2,
	fanCurvePoints: fanCurvePoints$2,
	fanDeckyOverride: fanDeckyOverride$2,
	fanDesktopControl: fanDesktopControl$2,
	fanDesktopOverride: fanDesktopOverride$2,
	fanDesktopPresets: fanDesktopPresets$2,
	fanExternalAction: fanExternalAction$2,
	fanExternalFailed: fanExternalFailed$2,
	fanGuidance: fanGuidance$2,
	fanHottest: fanHottest$2,
	fanLivePresets: fanLivePresets$2,
	fanManualControl: fanManualControl$2,
	fanManualShort: fanManualShort$2,
	fanModeCurve: fanModeCurve$2,
	fanModeFirmware: fanModeFirmware$2,
	fanModeFixed: fanModeFixed$2,
	fanModeMix: fanModeMix$2,
	fanOperationFailed: fanOperationFailed$2,
	fanOverview: fanOverview$2,
	fanPresets: fanPresets$2,
	fanPresetsHint: fanPresetsHint$2,
	fanPump: fanPump$2,
	fanPumpFloor: fanPumpFloor$2,
	fanPwmChannel: fanPwmChannel$2,
	fanQuiet: fanQuiet$2,
	fanResume: fanResume$2,
	fanRpmObserved: fanRpmObserved$2,
	fanServiceDrives: fanServiceDrives$2,
	fanSharedFloor: fanSharedFloor$2,
	fanStopped: fanStopped$2,
	fanUnverified: fanUnverified$2,
	fanWiring: fanWiring$2,
	fans: fans$2,
	gameCommunity: gameCommunity$2,
	gameCpuNote: gameCpuNote$2,
	gameCurrent: gameCurrent$2,
	gameNoProfile: gameNoProfile$2,
	gameNotRunning: gameNotRunning$2,
	gameProfileActive: gameProfileActive$2,
	gameProfileApplied: gameProfileApplied$2,
	gameProfileNotApplied: gameProfileNotApplied$2,
	gameProfileRestored: gameProfileRestored$2,
	gameProfileSave: gameProfileSave$2,
	gameProfilesAction: gameProfilesAction$2,
	gameProfilesFailed: gameProfilesFailed$2,
	gameSavedShort: gameSavedShort$2,
	gamesEmpty: gamesEmpty$2,
	gddr6Action: gddr6Action$2,
	gddr6Failed: gddr6Failed$2,
	gddr6LiveButton: gddr6LiveButton$2,
	gddr6LiveLeft: gddr6LiveLeft$2,
	gddr6Monitoring: gddr6Monitoring$2,
	gddr6MonitoringHint: gddr6MonitoringHint$2,
	gddr6Off: gddr6Off$2,
	gddr6PatchButton: gddr6PatchButton$2,
	gddr6PatchConfirm: gddr6PatchConfirm$2,
	gddr6PatchInactive: gddr6PatchInactive$2,
	gddr6PatchOk: gddr6PatchOk$2,
	gddr6PatchTitle: gddr6PatchTitle$2,
	gddr6Patching: gddr6Patching$2,
	gddr6Unavailable: gddr6Unavailable$2,
	governor: governor$2,
	governorConflict: governorConflict$2,
	governorMissing: governorMissing$2,
	governorService: governorService$2,
	governorStopped: governorStopped$2,
	governorUnresponsive: governorUnresponsive$2,
	gpuAction: gpuAction$2,
	gpuActiveRange: gpuActiveRange$2,
	gpuBusyCause: gpuBusyCause$2,
	gpuBusyFailed: gpuBusyFailed$2,
	gpuBusyGuidance: gpuBusyGuidance$2,
	gpuCause: gpuCause$2,
	gpuConflictFailed: gpuConflictFailed$2,
	gpuDbusAction: gpuDbusAction$2,
	gpuDbusCause: gpuDbusCause$2,
	gpuDbusFailed: gpuDbusFailed$2,
	gpuDetails: gpuDetails$2,
	gpuFabricClock: gpuFabricClock$2,
	gpuLive: gpuLive$2,
	gpuMemoryClock: gpuMemoryClock$2,
	gpuOperationFailed: gpuOperationFailed$2,
	gpuRangeAction: gpuRangeAction$2,
	gpuRangeCause: gpuRangeCause$2,
	gpuRangeFailed: gpuRangeFailed$2,
	gpuResets: gpuResets$2,
	gpuResetsHint: gpuResetsHint$2,
	gpuResetsNone: gpuResetsNone$2,
	gpuServiceAction: gpuServiceAction$2,
	gpuServiceFailed: gpuServiceFailed$2,
	gpuSocClock: gpuSocClock$2,
	gpuValidatedRange: gpuValidatedRange$2,
	gpuVerifyFailed: gpuVerifyFailed$2,
	gpuVoltage: gpuVoltage$2,
	gpuVoltageFailed: gpuVoltageFailed$2,
	hardwareAction: hardwareAction$2,
	hardwareFailed: hardwareFailed$2,
	helperAction: helperAction$2,
	helperCause: helperCause$2,
	helperFailed: helperFailed$2,
	hide: hide$2,
	highFrequencyCyanOnly: highFrequencyCyanOnly$2,
	highFrequencyPoints: highFrequencyPoints$2,
	highFrequencyPointsHint: highFrequencyPointsHint$2,
	inputVoltage: inputVoltage$2,
	install: install$2,
	installExactProfile: installExactProfile$2,
	internalAction: internalAction$2,
	internalFailed: internalFailed$2,
	keep: keep$2,
	language: language$2,
	launchCoach: launchCoach$2,
	launchCoachHint: launchCoachHint$2,
	launchCoachNeedsProton: launchCoachNeedsProton$2,
	launchCoachNext: launchCoachNext$2,
	layoutGrid: layoutGrid$2,
	layoutList: layoutList$2,
	likelyCause: likelyCause$2,
	liveRoutingUnchanged: liveRoutingUnchanged$2,
	loadingCpu: loadingCpu$2,
	loadingGpu: loadingGpu$2,
	loadingTopology: loadingTopology$2,
	manualApplyWarning: manualApplyWarning$2,
	memory: memory$2,
	memoryAllocation: memoryAllocation$2,
	memoryAndVideo: memoryAndVideo$2,
	memoryBackingSwap: memoryBackingSwap$2,
	memoryFree: memoryFree$2,
	memoryMonitoring: memoryMonitoring$2,
	memoryVideo: memoryVideo$2,
	mode: mode$2,
	monitoring: monitoring$2,
	more: more$2,
	next: next$2,
	no: no$2,
	noResponseAction: noResponseAction$2,
	noResponseFailed: noResponseFailed$2,
	oberonBusy: oberonBusy$2,
	oberonIdle: oberonIdle$2,
	oberonReady: oberonReady$2,
	operationInProgress: operationInProgress$2,
	panelAppearance: panelAppearance$2,
	panelBack: panelBack$2,
	panelDefaultMonitor: panelDefaultMonitor$2,
	panelEntryView: panelEntryView$2,
	panelHome: panelHome$2,
	panelLastView: panelLastView$2,
	panelMemoryTimeout: panelMemoryTimeout$2,
	panelMinutesLeft: panelMinutesLeft$2,
	panelQuick: panelQuick$2,
	panelResetAppearance: panelResetAppearance$2,
	panelSelected: panelSelected$2,
	panelSensorGroup: panelSensorGroup$2,
	pending: pending$2,
	perGameProfiles: perGameProfiles$2,
	persistent: persistent$2,
	personalization: personalization$2,
	power: power$2,
	privilegeAction: privilegeAction$2,
	privilegeFailed: privilegeFailed$2,
	profileBalanced: profileBalanced$2,
	profileBenchmark: profileBenchmark$2,
	profileGaming: profileGaming$2,
	profileRecovery: profileRecovery$2,
	protocolAction: protocolAction$2,
	protocolCause: protocolCause$2,
	protocolFailed: protocolFailed$2,
	pythonAction: pythonAction$2,
	ramTotal: ramTotal$2,
	ramUsed: ramUsed$2,
	readOnly: readOnly$2,
	refreshInterval: refreshInterval$2,
	refreshIntervalHint: refreshIntervalHint$2,
	remove: remove$2,
	removeGame: removeGame$2,
	reportRecorded: reportRecorded$2,
	reportTarget: reportTarget$2,
	reportsClear: reportsClear$2,
	reportsEmpty: reportsEmpty$2,
	reportsSend: reportsSend$2,
	reportsSendAll: reportsSendAll$2,
	reportsSent: reportsSent$2,
	reportsTab: reportsTab$2,
	requestAction: requestAction$2,
	requestFailed: requestFailed$2,
	restartService: restartService$2,
	restore: restore$2,
	retryGuidance: retryGuidance$2,
	runAutomaticFirst: runAutomaticFirst$2,
	safeCuMinimum: safeCuMinimum$2,
	safeRange: safeRange$2,
	save: save$2,
	savedGames: savedGames$2,
	sensorInventory: sensorInventory$2,
	sensorLayout: sensorLayout$2,
	sensorReading: sensorReading$2,
	serviceNotInstalled: serviceNotInstalled$2,
	serviceRemovedBootProfile: serviceRemovedBootProfile$2,
	serviceRunningBoot: serviceRunningBoot$2,
	serviceRunningNoBoot: serviceRunningNoBoot$2,
	serviceStarting: serviceStarting$2,
	serviceStopped: serviceStopped$2,
	serviceStoppedBoot: serviceStoppedBoot$2,
	settingsTab: settingsTab$2,
	sleepActions: sleepActions$2,
	sleepDescPause: sleepDescPause$2,
	sleepDescS3: sleepDescS3$2,
	sleepDescS4: sleepDescS4$2,
	sleepDiskDesc: sleepDiskDesc$2,
	sleepDiskPlatform: sleepDiskPlatform$2,
	sleepDiskShutdown: sleepDiskShutdown$2,
	sleepDiskStorage: sleepDiskStorage$2,
	sleepEightCores: sleepEightCores$2,
	sleepHibernateDisk: sleepHibernateDisk$2,
	sleepHibernateNow: sleepHibernateNow$2,
	sleepHibernateStatus: sleepHibernateStatus$2,
	sleepInstallHint: sleepInstallHint$2,
	sleepInstant: sleepInstant$2,
	sleepLoading: sleepLoading$2,
	sleepMode: sleepMode$2,
	sleepModePause: sleepModePause$2,
	sleepModeS3: sleepModeS3$2,
	sleepModeS4: sleepModeS4$2,
	sleepModule: sleepModule$2,
	sleepNotInstalled: sleepNotInstalled$2,
	sleepNow: sleepNow$2,
	sleepOff: sleepOff$2,
	sleepPauseNow: sleepPauseNow$2,
	sleepPowerOff: sleepPowerOff$2,
	sleepReady: sleepReady$2,
	sleepRefresh: sleepRefresh$2,
	sleepResumeNow: sleepResumeNow$2,
	sleepShutdownDefault: sleepShutdownDefault$2,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$2,
	sleepShutdownWake: sleepShutdownWake$2,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$2,
	sleepStatus: sleepStatus$2,
	sleepTab: sleepTab$2,
	sleepThreads: sleepThreads$2,
	sleepTitle: sleepTitle$2,
	sleepUnlockedWarn: sleepUnlockedWarn$2,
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
	ttmAction: ttmAction$2,
	ttmApply: ttmApply$2,
	ttmApplyDescription: ttmApplyDescription$2,
	ttmCause: ttmCause$2,
	ttmFailed: ttmFailed$2,
	ttmGttOverride: ttmGttOverride$2,
	ttmHelp: ttmHelp$2,
	ttmKernelDefault: ttmKernelDefault$2,
	ttmLegacy: ttmLegacy$2,
	ttmLimit: ttmLimit$2,
	ttmNextBoot: ttmNextBoot$2,
	ttmNow: ttmNow$2,
	ttmReading: ttmReading$2,
	ttmSetElsewhere: ttmSetElsewhere$2,
	ttmSetElsewhereShort: ttmSetElsewhereShort$2,
	ttmTitle: ttmTitle$2,
	ttmUnavailable: ttmUnavailable$2,
	ttmVramPending: ttmVramPending$2,
	unavailable: unavailable$2,
	unchanged: unchanged$2,
	unknownCause: unknownCause$2,
	unlockFrequencies: unlockFrequencies$2,
	usage: usage$2,
	voltageApplyPoints: voltageApplyPoints$2,
	voltageConfirm: voltageConfirm$2,
	voltageCustom: voltageCustom$2,
	voltageDiscard: voltageDiscard$2,
	voltageGovernor: voltageGovernor$2,
	voltageHint: voltageHint$2,
	voltageLab: voltageLab$2,
	voltageNeedsCyan: voltageNeedsCyan$2,
	vramAction: vramAction$2,
	vramApply: vramApply$2,
	vramApplyDescription: vramApplyDescription$2,
	vramCurrentSize: vramCurrentSize$2,
	vramFailed: vramFailed$2,
	vramPartition: vramPartition$2,
	vramPending: vramPending$2,
	vramRebootRequired: vramRebootRequired$2,
	vramTtmConflict: vramTtmConflict$2,
	vramUnavailable: vramUnavailable$2,
	vrmUnavailable: vrmUnavailable$2,
	waitingForSample: waitingForSample$2,
	yes: yes$2
};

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
var backendFailed$1 = "Бэкенд плагина столкнулся с неожиданной ошибкой.";
var board$1 = "Плата";
var boardSetup$1 = "Настройка платы";
var bootAfterRestart$1 = "Вступит в силу после перезагрузки.";
var bootCh7218Fix$1 = "Исправить чёрный экран на CH7218";
var bootCh7218Vrr$1 = "Принудительный VRR на CH7218";
var bootCuWarning$1 = "Сначала отключите службу CU Live Manager. Используйте эту опцию только если плата стабильно работает с 40 вычислительными блоками.";
var bootDisableHdmi21$1 = "Отключить HDMI 2.1 и DSC";
var bootDisableMitigations$1 = "Отключить защитные меры процессора";
var bootDisableRelink$1 = "Отключить восстановление изображения";
var bootDisableSmt$1 = "Отключить SMT";
var bootDistro$1 = "Дистрибутив";
var bootDynamicUma$1 = "Динамическая UMA";
var bootDynamicUmaOptout$1 = "Отключить патч динамической UMA 512 МиБ";
var bootExternal$1 = "Задано вне Control Center";
var bootForceDsc$1 = "Принудительный DSC на VMM7100";
var bootGddr6$1 = "Загружать датчик GDDR6 при старте";
var bootGddr6Warning$1 = "Датчик GDDR6 использует тот же почтовый ящик SMU, что и Cyan в режиме SMU.";
var bootHdr10$1 = "Фиксированные данные HDR10+ (экспериментально)";
var bootHdrFormat$1 = "54 шестнадцатеричные цифры, начиная с 8b8490.";
var bootIntelIommu$1 = "Флаг Intel IOMMU (Anti-cheat / EAC)";
var bootIntelIommuWarning$1 = "Добавляет intel_iommu=on в параметры ядра. Оборудование AMD игнорирует этот флаг, но Easy Anti-Cheat (например, Fortnite) требует его наличия при загрузке. Изменение вступит в силу после перезагрузки и может быть отменено в Control Center.";
var bootInvalidValue$1 = "Проверьте формат параметра.";
var bootIommu$1 = "Строгий режим IOMMU (Anti-cheat / EAC)";
var bootIommuWarning$1 = "Добавляет iommu.passthrough=0 в параметры ядра — требуется для Easy Anti-Cheat (например, Fortnite) в Linux. Убедитесь, что фикс IOMMU GPU от Ciphay установлен, чтобы GPU BC-250 оставался в режиме identity. Изменение вступит в силу после перезагрузки и может быть отменено в Control Center.";
var bootIsUnsupported$1 = "Недоступно в текущем ядре";
var bootKexec$1 = "Отключить kexec при загрузке (Anti-cheat / EAC)";
var bootKexecWarning$1 = "Добавляет sysctl.kernel.kexec_load_disabled=1 в командную строку ядра, чтобы запущенное ядро нельзя было заменить через kexec. Требуется для Easy Anti-Cheat (например, Fortnite) в Linux. Изменение вступает в силу после перезагрузки и может быть отменено в Control Center.";
var bootLoader$1 = "Загрузчик";
var bootLoading$1 = "Проверка параметров загрузки…";
var bootLockdown$1 = "Блокировка ядра · integrity (Anti-cheat / EAC)";
var bootLockdownWarning$1 = "Добавляет lockdown=integrity в параметры ядра для блокировки неподписанных изменений ядра — требуется для Easy Anti-Cheat (например, Fortnite) в Linux. Примечание: пока режим активен, прямая запись через flashrom заблокирована до его отключения. Изменение вступит в силу после перезагрузки и может быть отменено в Control Center.";
var bootLsm$1 = "Стек BPF LSM (Ubuntu 26.04 и старше · EAC)";
var bootLsmWarning$1 = "Добавляет lsm=landlock,lockdown,yama,integrity,apparmor,bpf в параметры ядра. Easy Anti-Cheat Linux v2 требует этого на Ubuntu 26.04 и старше вместе с lockdown=integrity, iommu.passthrough=0 и sysctl.kernel.kexec_load_disabled=1. Изменение вступит в силу после перезагрузки и может быть отменено в Control Center.";
var bootMastag$1 = "Параметры ядра MastaG";
var bootMitigationsWarning$1 = "Отключение защитных мер снижает защиту от уязвимостей процессора.";
var bootMuteMessages$1 = "Скрыть сообщения загрузки";
var bootNonHws$1 = "Использовать планировщик GPU без HWS";
var bootNvmePollQueues$1 = "Очереди опроса NVMe (сон S3)";
var bootParameters$1 = "Параметры загрузки";
var bootPendingRestart$1 = "Ожидает перезагрузки";
var bootRecheck$1 = "Обновить параметры загрузки";
var bootRelink$1 = "Восстановить изображение при загрузке";
var bootRestoreDefault$1 = "Восстановить значение по умолчанию";
var bootSmtLive$1 = "SMT сейчас (текущая сессия)";
var bootSmtLiveNote$1 = "Мгновенно переключает многопоточность SMT без перезагрузки; сбрасывается при следующем запуске.";
var bootSmuGuard$1 = "Защита SMU при загрузке";
var bootUnlockCu$1 = "Разблокировать 40 вычислительных блоков";
var bootUnsupported$1 = "Эта конфигурация загрузки здесь не поддерживается. Проверьте параметры в режиме рабочего стола.";
var bootWgpFormat$1 = "Четыре шестнадцатеричные маски, например 0x1,0x1,0x1,0x1.";
var bootWgpMask$1 = "Выборочная маска CU";
var busyAction$1 = "Дождитесь завершения текущей операции, обновите ее и повторите попытку.";
var busyCause$1 = "Предыдущая печатная машина, рабочий процесс рабочего стола или внешний набор инструментов по-прежнему сохраняют аппаратную блокировку.";
var busyFailed$1 = "Другая операция BC250 все еще выполняется.";
var cancel$1 = "Отмена";
var channel$1 = "Канал PWM";
var close$1 = "Уволить";
var communityAppliedAll$1 = "Настройки сообщества применены для {game}.";
var communityAppliedLaunch$1 = "Параметры запуска этой игры в Steam обновлены.";
var communityAppliedProton$1 = "Выбрана версия Proton: {tool}.";
var communityAppliedRadv$1 = "Правило RADV в ~/.drirc активно";
var communityApplyAll$1 = "Apply fix";
var communityApplyLaunch$1 = "Apply launch";
var communityApplyProton$1 = "Set Proton";
var communityBackToList$1 = "All games";
var communityFrameGen$1 = "Frame Gen";
var communityFrameGenOn$1 = "Вкл.";
var communityMastagHint$1 = "MastaG Proton автоматически применяет подходящие настройки при запуске игры.";
var communityMastagTitle$1 = "Набор настроек MastaG Proton";
var communityModeAll$1 = "All";
var communityModeAuto$1 = "Auto";
var communityModeMatching$1 = "Match";
var communityModeOff$1 = "Off";
var communityNoCompatibleInstalled$1 = "Установленных игр Steam пока нет в этих каталогах.";
var communityOverlayChoice$1 = "Сохранить выбор в оверлее";
var communityPresets$1 = "Community presets";
var communityPresetsEmpty$1 = "Для этой игры не найден набор настроек сообщества.";
var communityPresetsNotLoaded$1 = "Каталоги ещё не загружены. Обновите их, чтобы проверить настройки MastaG и сообщества.";
var communityPresetsPartial$1 = "Часть каталогов не обновилась: {sources}. Сохранены данные из кэша.";
var communityPresetsRefresh$1 = "Refresh catalogs";
var communityPresetsRefreshing$1 = "Refreshing…";
var communityPresetsUpdated$1 = "Catalogs updated.";
var communityRestore$1 = "Reset fix";
var communityRestored$1 = "Настройки сообщества для этой игры сброшены.";
var communitySelectInstalled$1 = "Установленные совместимые игры";
var communitySteamApiUnavailable$1 = "Интерфейс Steam здесь недоступен. Правило RADV сохранено. Задайте параметры Steam в режиме рабочего стола.";
var communityUpscaler$1 = "Масштабирование";
var compatApply$1 = "Применить совместимость";
var compatConfirm$1 = "Cyan перезапустится, чтобы применить это. Если он отвечал, текущий диапазон частот будет восстановлен.";
var compatFixFrequency$1 = "Исправить частоты";
var compatFixMetrics$1 = "Исправить метрики";
var compatHint$1 = "Трогайте это только если показания выше выглядят неверно.";
var compatNeedsCyan$1 = "Установите Cyan (или остановите Oberon) в режиме рабочего стола, чтобы изменить это.";
var compatProcessWarning$1 = "Чтение process перебирает каждый открытый файл каждой программы. Пока открыта игра, Cyan перестаёт отвечать: диапазон, точки +2000 МГц и лаборатория напряжения не работают, пока игра не закроется. busy-flag — значение по умолчанию.";
var compatSetMethod$1 = "Метод governor";
var compatStaged$1 = "Cyan не запущен: изменение сохраняется, и Cyan перезапускается с ним (если включён) или применит его при следующем запуске.";
var compatTemperature$1 = "Чтение температуры";
var compatTitle$1 = "Совместимость";
var compatUsage$1 = "Чтение загрузки";
var compute$1 = "ВЫЧИСЛИТЕЛЬНЫЕ БЛОКИ";
var contextAction$1 = "На этой системе используйте BC250 Центр управления в режиме рабочего стола.";
var contextFailed$1 = "Эта система не может запустить быстрый доступ.";
var controller$1 = "Контроллер";
var copied$1 = "Подробности скопированы";
var copyDetails$1 = "Копировать подробности";
var copyFailed$1 = "Копирование здесь недоступно";
var couchApply$1 = "Применить профиль";
var couchMemoryTitle$1 = "Профили памяти Couch 250";
var couchRestore$1 = "Восстановить прежние настройки";
var cpuApplyAuto$1 = "Применить OC · автоматическое масштабирование";
var cpuApplyManual$1 = "Применить OC · ручная шкала";
var cpuApplying$1 = "Применение разгона CPU";
var cpuCause$1 = "Детектор, зависимость стресса, помощник SMU или выбранный профиль не завершились безопасно.";
var cpuCoreLabel$1 = "Ядро";
var cpuCoreLocked$1 = "Заблокировано";
var cpuCoresSummary$1 = "{active}/{total} ядер · {threads} потоков";
var cpuDetectHelp$1 = "Калибруется под нагрузкой и получает точный результат";
var cpuDetected$1 = "Обнаруженная конфигурация";
var cpuEstimatedVid$1 = "Расчётный VID";
var cpuFrequency$1 = "Целевая частота";
var cpuGuidance$1 = "Просмотрите проверенный профиль в режиме рабочего стола.";
var cpuHelperUnavailable$1 = "Защищенный помощник CPU недоступен.";
var cpuLiveClock$1 = "Живая частота";
var cpuManual$1 = "Ручная шкала";
var cpuManualHelp$1 = "Требуется автоматическое обнаружение на этой частоте";
var cpuModeBoot$1 = "Служба загрузки";
var cpuMonitorApplying$1 = "Подождите: разгон CPU до {target} МГц применяется и проверяется нагрузкой. Следите за температурами.";
var cpuNeedsDetection$1 = "Запустите временное обнаружение перед применением или сохранением профиля.";
var cpuNow$1 = "Текущая частота";
var cpuOcTitle$1 = "Разгон";
var cpuOnBoot$1 = "Применяется при загрузке";
var cpuOperationFailed$1 = "Не удалось выполнить операцию CPU.";
var cpuPleaseWait$1 = "Пожалуйста, подождите · тест идет";
var cpuPresetBoardAverage$1 = "Средняя плата";
var cpuPresetMidPoint$1 = "Середина";
var cpuPresetSafeMaximum$1 = "Безопасный максимум";
var cpuScale$1 = "масштаб SMU";
var cpuServiceAction$1 = "Устанавливайте её только после того, как точный профиль прошёл живой тест в этой загрузке.";
var cpuServiceFailed$1 = "Служба загрузки CPU не изменилась.";
var cpuStatusUnavailable$1 = "Не удалось прочитать состояние защищенного CPU.";
var cpuTarget$1 = "Цель";
var cpuTemperature$1 = "Температура";
var cpuThermalLimit$1 = "Тепловой предел";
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
var cuKernelAction$1 = "Отключите разблокировку CU в ядре в режиме рабочего стола, чтобы менять маршрутизацию здесь.";
var cuKernelFailed$1 = "Вычислительными блоками управляет ядро.";
var cuKernelManaged$1 = "Ядро BC-250 управляет вычислительными блоками (bc250_cc_write_mode=3) и разблокировало их все при загрузке. Эта вкладка только для чтения; отключите разблокировку CU ядром в режиме рабочего стола, чтобы изменить маршрутизацию.";
var cuOperationFailed$1 = "Не удалось выполнить операцию CU.";
var current$1 = "ТЕКУЩЕЕ";
var desktopCode$1 = "Код рабочего стола";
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
var exitStatus$1 = "Код выхода";
var external$1 = "Топология изменена за пределами быстрого доступа.";
var fan$1 = "ФАН";
var fanBalanced$1 = "Сбалансированный";
var fanBoost$1 = "Усиленный";
var fanCause$1 = "Драйвер NCT, маршрут hwmon, канал PWM или обратная запись недоступны.";
var fanCurvePoints$1 = "Кривая · {count} точек";
var fanDeckyOverride$1 = "Временное управление Decky";
var fanDesktopControl$1 = "Управление с рабочего стола";
var fanDesktopOverride$1 = "Ручное изменение с рабочего стола";
var fanDesktopPresets$1 = "Профили рабочего стола";
var fanExternalAction$1 = "Сначала верните управление на странице «Вентиляторы» в режиме рабочего стола.";
var fanExternalFailed$1 = "Вентилятор передан другой программе.";
var fanGuidance$1 = "Верните канал в автоматический режим и повторите попытку.";
var fanHottest$1 = "Самый горячий датчик";
var fanLivePresets$1 = "Временные профили";
var fanManualControl$1 = "Ручное управление ШИМ";
var fanManualShort$1 = "Ручной ШИМ";
var fanModeCurve$1 = "Кривая";
var fanModeFirmware$1 = "BIOS";
var fanModeFixed$1 = "Фиксированная";
var fanModeMix$1 = "Смесь";
var fanOperationFailed$1 = "Сбой в работе вентилятора.";
var fanOverview$1 = "Обзор";
var fanPresets$1 = "Пресеты";
var fanPresetsHint$1 = "Каждый пресет задаёт все активные системные вентиляторы вместе, но никогда PWM2 или разъём, отмеченный как помпа. Скорости начинаются с 20 %.";
var fanPump$1 = "Помпа";
var fanPumpFloor$1 = "Этот разъём питает помпу: она никогда не работает ниже 30 %.";
var fanPwmChannel$1 = "Разъёмы вентиляторов";
var fanQuiet$1 = "Тихий";
var fanResume$1 = "Возобновить службу вентиляторов";
var fanRpmObserved$1 = "RPMнаблюдал";
var fanServiceDrives$1 = "Этим разъёмом управляет служба вентиляторов рабочего стола. Скорость, заданная здесь, приостанавливает её до возобновления.";
var fanSharedFloor$1 = "Для фиксированной скорости Decky использует не менее 20%.";
var fanStopped$1 = "Вентилятор остановлен";
var fanUnverified$1 = "проводка не проверена";
var fanWiring$1 = "PWM 2 — канал по умолчанию; проверьте проводку насоса/вентилятора перед применением ручной скорости.";
var fans$1 = "Вентиляторы";
var gameCommunity$1 = "Сообщество";
var gameCpuNote$1 = "CPU сохраняет текущую настройку: её разгон считается надёжным только после стресс-теста, который нельзя запускать при каждом старте игры.";
var gameCurrent$1 = "В игре";
var gameNoProfile$1 = "Без профиля: используются текущие настройки";
var gameNotRunning$1 = "Запустите игру, чтобы назначить ей свой профиль GPU и вентиляторов.";
var gameProfileActive$1 = "АКТИВЕН";
var gameProfileApplied$1 = "Профиль игры применён";
var gameProfileNotApplied$1 = "Профиль игры не применён";
var gameProfileRestored$1 = "Прежние настройки восстановлены";
var gameProfileSave$1 = "Сохранить для этой игры";
var gameProfilesAction$1 = "Удалите игру, в которую больше не играете, и сохраните снова.";
var gameProfilesFailed$1 = "Профиль для игры не сохранён.";
var gameSavedShort$1 = "Сохранённые";
var gamesEmpty$1 = "Сохранённых игр пока нет.";
var gddr6Action$1 = "Нужны прошивка P3.0 и регулятор GPU, который уже полностью запустился.";
var gddr6Failed$1 = "Патч температуры GDDR6 не применён.";
var gddr6LiveButton$1 = "Мониторинг в реальном времени";
var gddr6LiveLeft$1 = "В реальном времени · осталось {minutes} мин";
var gddr6Monitoring$1 = "Мониторинг GDDR6";
var gddr6MonitoringHint$1 = "Читает через SMU температуру каждого чипа памяти, пока включён, не дольше 10 минут; затем выключается сам, как в приложении для рабочего стола. SMU делят governor GPU и разгон CPU.";
var gddr6Off$1 = "Мониторинг выключен";
var gddr6PatchButton$1 = "Применить патч GDDR6 (эта загрузка)";
var gddr6PatchConfirm$1 = "Записывает в SMU проверенный патч bc250-memory-temperature, чтобы до следующей перезагрузки можно было читать температуры памяти. Он получен обратной разработкой и, по словам автора, не полностью проверен: неверное состояние может нарушить работу GDDR6 и вызвать нестабильность или зависание. Только для прошивки P3.0; ждёт, если governor GPU запускается.";
var gddr6PatchInactive$1 = "Патч GDDR6 не применён в этой загрузке.";
var gddr6PatchOk$1 = "Применить патч";
var gddr6PatchTitle$1 = "Применить патч температуры GDDR6?";
var gddr6Patching$1 = "Применяется патч GDDR6…";
var gddr6Unavailable$1 = "Не обнаружено · сначала примените патч SMU в режиме рабочего стола.";
var governor$1 = "Governor";
var governorConflict$1 = "Cyan и Oberon активны. Остановите один в режиме рабочего стола.";
var governorMissing$1 = "Включите Cyan или Oberon в режиме рабочего стола.";
var governorService$1 = "Служба регулятора";
var governorStopped$1 = "Служба governor не запущена. Используйте «Включить службу» ниже.";
var governorUnresponsive$1 = "Cyan не отвечает (чтение загрузки \"process\" блокирует его при запущенной игре). Управление диапазоном не сработает, пока он не ответит; переключите чтение загрузки на busy-flag.";
var gpuAction$1 = "Обновите статус GPU и проверьте активный регулятор в режиме рабочего стола.";
var gpuActiveRange$1 = "Активный диапазон";
var gpuBusyCause$1 = "GPU не находится в состоянии ожидания, необходимом для этого изменения Oberon.";
var gpuBusyFailed$1 = "GPU не находится в простое.";
var gpuBusyGuidance$1 = "Подождите, пока GPU вернется к частоте 1000 МГц, затем повторите попытку.";
var gpuCause$1 = "Активный регулятор или рабочее состояние оборудования не подтвердили запрошенное изменение.";
var gpuConflictFailed$1 = "Cyan и Oberon активны одновременно.";
var gpuDbusAction$1 = "В режиме рабочего стола оставьте один регулятор активным и подождите, пока D-Bus не отобразится «Подключено».";
var gpuDbusCause$1 = "Cyan остановлен, все еще запускается, неправильно настроен или конфликтует с Oberon.";
var gpuDbusFailed$1 = "Элементы управления регулятором GPU не готовы.";
var gpuDetails$1 = "Подробности";
var gpuFabricClock$1 = "Частота fabric";
var gpuLive$1 = "Живой GPU";
var gpuMemoryClock$1 = "Частота памяти";
var gpuOperationFailed$1 = "Не удалось выполнить операцию GPU.";
var gpuRangeAction$1 = "Обновите и выберите один из профилей GPU или безопасных точек, отображаемых в данный момент.";
var gpuRangeCause$1 = "Запрошенная точка находится за пределами безопасной таблицы, о которой сообщает активный регулятор.";
var gpuRangeFailed$1 = "Выбранный диапазон GPU сейчас не поддерживается.";
var gpuResets$1 = "Сбросы GPU";
var gpuResetsHint$1 = "Журнал ядра показывает, что GPU зависал с момента загрузки. Подробности — в разделе GPU › Подробности.";
var gpuResetsNone$1 = "Нет с момента загрузки";
var gpuServiceAction$1 = "В режиме рабочего стола оставьте включённым только один регулятор и проверьте состояние его службы.";
var gpuServiceFailed$1 = "Служба регулятора GPU не изменилась.";
var gpuSocClock$1 = "Частота SoC";
var gpuValidatedRange$1 = "Проверенный диапазон";
var gpuVerifyFailed$1 = "GPU не подтвердил изменение.";
var gpuVoltage$1 = "Напряжение";
var gpuVoltageFailed$1 = "Кривая напряжения GPU не изменена.";
var hardwareAction$1 = "Перезагрузитесь с ядром BC250 и проверьте, что GPU (1002:13fe) есть в списке.";
var hardwareFailed$1 = "Оборудование BC-250 не обнаружено.";
var helperAction$1 = "Переустановите BC250 Центр управления из режима рабочего стола и восстановите быстрый доступ.";
var helperCause$1 = "Помощник отсутствует, имеет неправильный root-владелец или может быть изменен другим пользователем.";
var helperFailed$1 = "Защищенный помощник BC250 отсутствует или небезопасен.";
var hide$1 = "Скрыть детали";
var highFrequencyCyanOnly$1 = "Доступно только при активном governor Cyan.";
var highFrequencyPoints$1 = "TOML-точки выше 2000 МГц";
var highFrequencyPointsHint$1 = "Экспериментально. Стабильность не гарантируется, возможен сбой экрана или системы. Это редактирует только файл TOML и не меняет активный диапазон GPU.";
var inputVoltage$1 = "Вход";
var install$1 = "Установить службу";
var installExactProfile$1 = "Будет установлен только тот профиль, который был применен и проверен во время этой загрузки.";
var internalAction$1 = "Повторите попытку один раз; если ошибка повторится, скопируйте подробности для поддержки.";
var internalFailed$1 = "Помощник неожиданно остановился.";
var keep$1 = "Держите цель";
var language$1 = "Язык";
var launchCoach$1 = "Помощник первого запуска";
var launchCoachHint$1 = "Предлагает настроить совместимую игру при первом запуске.";
var launchCoachNeedsProton$1 = "Чтобы использовать эти параметры графики, выберите установленный Proton от MastaG.";
var launchCoachNext$1 = "Сохранённые параметры вступят в силу при следующем запуске игры.";
var layoutGrid$1 = "Сетка";
var layoutList$1 = "Список";
var likelyCause$1 = "Вероятная причина";
var liveRoutingUnchanged$1 = "Живая маршрутизация не изменится.";
var loadingCpu$1 = "Чтение помощника CPU и телеметрии…";
var loadingGpu$1 = "Чтение состояния GPU…";
var loadingTopology$1 = "Чтение топологии WGP…";
var manualApplyWarning$1 = "Проверяется нагрузкой, как на рабочем столе: шаги по 100 МГц до найденной частоты с этой шкалой (около 1–2 мин). Если шаг не пройден, восстанавливается найденный профиль. Следите за температурой перед установкой службы.";
var memory$1 = "ПАМЯТЬ";
var memoryAllocation$1 = "Распределение";
var memoryAndVideo$1 = "Память и видео";
var memoryBackingSwap$1 = "Подкачка на диске";
var memoryFree$1 = "Доступно";
var memoryMonitoring$1 = "Мониторинг памяти";
var memoryVideo$1 = "Графика";
var mode$1 = "Режим";
var monitoring$1 = "Мониторинг";
var more$1 = "Больше частот";
var next$1 = "Следующий шаг";
var no$1 = "Нет";
var noResponseAction$1 = "Закройте и снова откройте быстрый доступ; если ошибка повторится, перезапустите Decky Loader.";
var noResponseFailed$1 = "Бэкенд плагина не ответил.";
var oberonBusy$1 = "Подождите, пока GPU вернется к частоте 1000 МГц.";
var oberonIdle$1 = "Изменения только на холостом ходу";
var oberonReady$1 = "Готов измениться";
var operationInProgress$1 = "Выполняется операция; состояние GPU/CU возобновится после её завершения.";
var panelAppearance$1 = "Внешний вид";
var panelBack$1 = "Назад";
var panelDefaultMonitor$1 = "Начальная группа датчиков";
var panelEntryView$1 = "При открытии быстрого доступа";
var panelHome$1 = "Главное меню";
var panelLastView$1 = "Последняя страница";
var panelMemoryTimeout$1 = "Длительность опроса GDDR6";
var panelMinutesLeft$1 = "Осталось {minutes} мин";
var panelQuick$1 = "Быстрый доступ";
var panelResetAppearance$1 = "Сбросить оформление";
var panelSelected$1 = "Выбрано";
var panelSensorGroup$1 = "Группа датчиков";
var pending$1 = "в ожидании";
var perGameProfiles$1 = "Профили для игр";
var persistent$1 = "Постоянно";
var personalization$1 = "Персонализация";
var power$1 = "ПИТАНИЕ";
var privilegeAction$1 = "Перезапустите Decky Loader; если ошибка повторится, переустановите быстрый доступ из режима рабочего стола.";
var privilegeFailed$1 = "Быстрый доступ запущен без прав root.";
var profileBalanced$1 = "Баланс";
var profileBenchmark$1 = "Бенчмарк";
var profileGaming$1 = "Игровой";
var profileRecovery$1 = "Восстановление";
var protocolAction$1 = "Восстановите быстрый доступ в режиме рабочего стола, затем перезапустите загрузчик Decky.";
var protocolCause$1 = "Была обновлена только часть Центра управления BC250, или Decky сохранил работу старого процесса плагина.";
var protocolFailed$1 = "Быстрый доступ и его помощник — это разные версии.";
var pythonAction$1 = "Помощнику нужен Python 3.11 или новее; обновите систему и переустановите из режима рабочего стола.";
var ramTotal$1 = "Всего ОЗУ";
var ramUsed$1 = "Использовано ОЗУ";
var readOnly$1 = "только чтение";
var refreshInterval$1 = "Интервал обновления";
var refreshIntervalHint$1 = "Определяет, как часто обновляются вкладка мониторинга и датчики GDDR6. Не влияет на скорость применения изменений.";
var remove$1 = "Удалить службу";
var removeGame$1 = "Удалить";
var reportRecorded$1 = "Записано";
var reportTarget$1 = "Действие / цель";
var reportsClear$1 = "Очистить";
var reportsEmpty$1 = "Ошибок не записано.";
var reportsSend$1 = "Отправить отчёт";
var reportsSendAll$1 = "Отправить все";
var reportsSent$1 = "Отчёт отправлен: {id}";
var reportsTab$1 = "Отчёты";
var requestAction$1 = "Закройте и снова откройте быстрый доступ, затем выберите одно из показанных значений.";
var requestFailed$1 = "Панель запросила значение, которое не предлагается.";
var restartService$1 = "Перезапустить службу";
var restore$1 = "Восстановить живое состояние";
var retryGuidance$1 = "Подождите несколько секунд и повторите попытку.";
var runAutomaticFirst$1 = "Сначала запустите автоматическое масштабирование";
var safeCuMinimum$1 = "Быстрый доступ обеспечивает безопасный минимум 24 CU.";
var safeRange$1 = "проверенный диапазон";
var save$1 = "Сохранить выбор";
var savedGames$1 = "Сохранённые игры";
var sensorInventory$1 = "Датчики ядра";
var sensorLayout$1 = "Вид датчиков";
var sensorReading$1 = "Чтение датчиков…";
var serviceNotInstalled$1 = "Служба регулятора не установлена. Подготовьте её в режиме рабочего стола.";
var serviceRemovedBootProfile$1 = "Услуга удалена; обнаруженный профиль остается доступным во время этой загрузки.";
var serviceRunningBoot$1 = "Работает · запускается при загрузке";
var serviceRunningNoBoot$1 = "Работает · не включена при загрузке";
var serviceStarting$1 = "Запуск или сбой запуска · повтор";
var serviceStopped$1 = "Остановлена · отключена при загрузке";
var serviceStoppedBoot$1 = "Остановлена · включена при загрузке";
var settingsTab$1 = "Настройки";
var sleepActions$1 = "БЫСТРЫЕ ДЕЙСТВИЯ";
var sleepDescPause$1 = "Быстрая пауза: приостанавливает игру (SIGSTOP), отключает звук, переводит телевизор в режим ожидания и снижает обороты вентиляторов (защита при 65 °C). Мгновенное возобновление, все ядра сохраняются.";
var sleepDescS3$1 = "ACPI S3 (~10 Вт): переход в сон менее чем за 1 с, пробуждение примерно за 6–15 с. Игра и сеанс сохраняются.";
var sleepDescS4$1 = "Гибернация S4 (~5,5 Вт): сохраняет содержимое ОЗУ на диск и выключает систему. Все разблокированные ядра остаются доступными.";
var sleepDiskDesc$1 = "Выберите «Выключение», если в режиме «Платформа» (ACPI) после гибернации продолжают работать вентиляторы или светодиоды.";
var sleepDiskPlatform$1 = "Платформа";
var sleepDiskShutdown$1 = "Выключение";
var sleepDiskStorage$1 = "На диск";
var sleepEightCores$1 = "8 ядер";
var sleepHibernateDisk$1 = "ВЫКЛЮЧЕНИЕ ПОСЛЕ ГИБЕРНАЦИИ S4";
var sleepHibernateNow$1 = "Гибернация (S4)";
var sleepHibernateStatus$1 = "Гибернация S4";
var sleepInstallHint$1 = "Установите его через BC250 Control Center → Дополнительные настройки → Совместимость → Система.";
var sleepInstant$1 = "Мгновенно";
var sleepLoading$1 = "Проверка режима сна…";
var sleepMode$1 = "РЕЖИМ КНОПКИ СНА";
var sleepModePause$1 = "Пауза";
var sleepModeS3$1 = "S3";
var sleepModeS4$1 = "S4";
var sleepModule$1 = "Модуль bc250_pm";
var sleepNotInstalled$1 = "Служба сна не установлена";
var sleepNow$1 = "Перейти в сон";
var sleepOff$1 = "Выключено";
var sleepPauseNow$1 = "Быстрая пауза";
var sleepPowerOff$1 = "ПОВЕДЕНИЕ ПРИ ВЫКЛЮЧЕНИИ";
var sleepReady$1 = "Готово";
var sleepRefresh$1 = "Обновить статус";
var sleepResumeNow$1 = "Снять с паузы";
var sleepShutdownDefault$1 = "Обычное";
var sleepShutdownDefaultDesc$1 = "Обычное выключение S5 с отключённым пробуждением по GPE, чтобы избежать самопроизвольного включения.";
var sleepShutdownWake$1 = "Пробуждение по USB";
var sleepShutdownWakeDesc$1 = "Использует S4 с zram (~5 Вт). Плату можно включить проводным геймпадом или через приёмник 2,4 ГГц в синем порту USB 3.0.";
var sleepStatus$1 = "ГОТОВНОСТЬ ПОСЛЕ ЗАГРУЗКИ";
var sleepTab$1 = "Сон";
var sleepThreads$1 = "Потоки ЦП";
var sleepTitle$1 = "ВСТРОЕННЫЙ РЕЖИМ СНА";
var sleepUnlockedWarn$1 = "При разблокированных 8 ядрах после пробуждения из S3 до перезагрузки доступны только 6. Чтобы сохранить все 8, используйте S4 или быструю паузу.";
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
var ttmAction$1 = "Прочитайте причину в разделе «Лимит памяти GPU» и повторите, когда загрузчик или rpm-ostree освободятся.";
var ttmApply$1 = "Применить лимит";
var ttmApplyDescription$1 = "Сохраняется как параметр загрузки ядра — тот же, что использует настольное приложение. В Bazzite rpm-ostree создаёт новое развёртывание, это может занять минуту.";
var ttmCause$1 = "Эта система не может сохранить параметр загрузки, лимит уже задан другим инструментом, или загрузчик либо rpm-ostree отклонили изменение.";
var ttmFailed$1 = "Не удалось изменить лимит памяти GPU.";
var ttmGttOverride$1 = "Задан amdgpu.gttsize={value}, он перекрывает этот лимит; сначала удалите его.";
var ttmHelp$1 = "Сколько системной памяти GPU может использовать сверх VRAM (GTT). Игры, которым не хватает VRAM, используют её.";
var ttmKernelDefault$1 = "По умолчанию ядра";
var ttmLegacy$1 = "Старая версия Control Center заново задаёт лимит при каждой загрузке; примените или сбросьте его один раз, чтобы перенести в параметр загрузки.";
var ttmLimit$1 = "Ограничение TTM";
var ttmNextBoot$1 = "Следующая загрузка";
var ttmNow$1 = "GTT сейчас";
var ttmReading$1 = "Чтение лимита памяти GPU…";
var ttmSetElsewhere$1 = "Этот лимит задан вне Control Center и остаётся без изменений.";
var ttmSetElsewhereShort$1 = "задано извне";
var ttmTitle$1 = "ЛИМИТ ПАМЯТИ GPU";
var ttmUnavailable$1 = "В этой системе нельзя задать лимит памяти GPU.";
var ttmVramPending$1 = "Ожидает новый размер VRAM: после следующей загрузки останется {size} системной памяти, поэтому большие лимиты не предлагаются.";
var unavailable$1 = "недоступен";
var unchanged$1 = "Без изменений";
var unknownCause$1 = "Быстрый доступ получил ошибку, которая еще не соответствует известному компоненту.";
var unlockFrequencies$1 = "Разблокировать частоты";
var usage$1 = "Загрузка";
var voltageApplyPoints$1 = "Применить точки";
var voltageConfirm$1 = "Губернатор Cyan перезапустится, чтобы прочитать новую кривую, затем текущий диапазон частот будет восстановлен. Проверьте стабильность, прежде чем полагаться на неё.";
var voltageCustom$1 = "Своя";
var voltageDiscard$1 = "Отменить";
var voltageGovernor$1 = "Governor";
var voltageHint$1 = "Повышает напряжение только для точек от 2000 МГц. Ниже можно менять одну точку шагом 5 мВ; значение губернатора — нижняя граница.";
var voltageLab$1 = "Лаборатория напряжения";
var voltageNeedsCyan$1 = "Запустите губернатор Cyan, чтобы изменить кривую напряжения.";
var vramAction$1 = "Выберите один из предложенных размеров; если ошибка повторится, примените его из режима рабочего стола.";
var vramApply$1 = "Применить VRAM";
var vramApplyDescription$1 = "Записывает объём VRAM напрямую в CMOS. Тактовая частота и тайминги памяти не изменяются.";
var vramCurrentSize$1 = "Текущий размер";
var vramFailed$1 = "Не удалось изменить размер VRAM.";
var vramPartition$1 = "РАЗДЕЛ VRAM";
var vramPending$1 = "Изменение ожидает";
var vramRebootRequired$1 = "Применяется после следующей перезагрузки.";
var vramTtmConflict$1 = "Лимит памяти GPU для следующей загрузки ({limit}) больше, чем {size} системной памяти, которые оставляет этот размер VRAM. Затем уменьшите лимит.";
var vramUnavailable$1 = "Разбиение VRAM недоступно на этой системе.";
var vrmUnavailable$1 = "Не обнаружено · см. руководство по датчику питания.";
var waitingForSample$1 = "Ожидание показаний";
var yes$1 = "Да";
var ru = {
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
	backendFailed: backendFailed$1,
	board: board$1,
	boardSetup: boardSetup$1,
	bootAfterRestart: bootAfterRestart$1,
	bootCh7218Fix: bootCh7218Fix$1,
	bootCh7218Vrr: bootCh7218Vrr$1,
	bootCuWarning: bootCuWarning$1,
	bootDisableHdmi21: bootDisableHdmi21$1,
	bootDisableMitigations: bootDisableMitigations$1,
	bootDisableRelink: bootDisableRelink$1,
	bootDisableSmt: bootDisableSmt$1,
	bootDistro: bootDistro$1,
	bootDynamicUma: bootDynamicUma$1,
	bootDynamicUmaOptout: bootDynamicUmaOptout$1,
	bootExternal: bootExternal$1,
	bootForceDsc: bootForceDsc$1,
	bootGddr6: bootGddr6$1,
	bootGddr6Warning: bootGddr6Warning$1,
	bootHdr10: bootHdr10$1,
	bootHdrFormat: bootHdrFormat$1,
	bootIntelIommu: bootIntelIommu$1,
	bootIntelIommuWarning: bootIntelIommuWarning$1,
	bootInvalidValue: bootInvalidValue$1,
	bootIommu: bootIommu$1,
	bootIommuWarning: bootIommuWarning$1,
	bootIsUnsupported: bootIsUnsupported$1,
	bootKexec: bootKexec$1,
	bootKexecWarning: bootKexecWarning$1,
	bootLoader: bootLoader$1,
	bootLoading: bootLoading$1,
	bootLockdown: bootLockdown$1,
	bootLockdownWarning: bootLockdownWarning$1,
	bootLsm: bootLsm$1,
	bootLsmWarning: bootLsmWarning$1,
	bootMastag: bootMastag$1,
	bootMitigationsWarning: bootMitigationsWarning$1,
	bootMuteMessages: bootMuteMessages$1,
	bootNonHws: bootNonHws$1,
	bootNvmePollQueues: bootNvmePollQueues$1,
	bootParameters: bootParameters$1,
	bootPendingRestart: bootPendingRestart$1,
	bootRecheck: bootRecheck$1,
	bootRelink: bootRelink$1,
	bootRestoreDefault: bootRestoreDefault$1,
	bootSmtLive: bootSmtLive$1,
	bootSmtLiveNote: bootSmtLiveNote$1,
	bootSmuGuard: bootSmuGuard$1,
	bootUnlockCu: bootUnlockCu$1,
	bootUnsupported: bootUnsupported$1,
	bootWgpFormat: bootWgpFormat$1,
	bootWgpMask: bootWgpMask$1,
	busyAction: busyAction$1,
	busyCause: busyCause$1,
	busyFailed: busyFailed$1,
	cancel: cancel$1,
	channel: channel$1,
	close: close$1,
	communityAppliedAll: communityAppliedAll$1,
	communityAppliedLaunch: communityAppliedLaunch$1,
	communityAppliedProton: communityAppliedProton$1,
	communityAppliedRadv: communityAppliedRadv$1,
	communityApplyAll: communityApplyAll$1,
	communityApplyLaunch: communityApplyLaunch$1,
	communityApplyProton: communityApplyProton$1,
	communityBackToList: communityBackToList$1,
	communityFrameGen: communityFrameGen$1,
	communityFrameGenOn: communityFrameGenOn$1,
	communityMastagHint: communityMastagHint$1,
	communityMastagTitle: communityMastagTitle$1,
	communityModeAll: communityModeAll$1,
	communityModeAuto: communityModeAuto$1,
	communityModeMatching: communityModeMatching$1,
	communityModeOff: communityModeOff$1,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled$1,
	communityOverlayChoice: communityOverlayChoice$1,
	communityPresets: communityPresets$1,
	communityPresetsEmpty: communityPresetsEmpty$1,
	communityPresetsNotLoaded: communityPresetsNotLoaded$1,
	communityPresetsPartial: communityPresetsPartial$1,
	communityPresetsRefresh: communityPresetsRefresh$1,
	communityPresetsRefreshing: communityPresetsRefreshing$1,
	communityPresetsUpdated: communityPresetsUpdated$1,
	communityRestore: communityRestore$1,
	communityRestored: communityRestored$1,
	communitySelectInstalled: communitySelectInstalled$1,
	communitySteamApiUnavailable: communitySteamApiUnavailable$1,
	communityUpscaler: communityUpscaler$1,
	compatApply: compatApply$1,
	compatConfirm: compatConfirm$1,
	compatFixFrequency: compatFixFrequency$1,
	compatFixMetrics: compatFixMetrics$1,
	compatHint: compatHint$1,
	compatNeedsCyan: compatNeedsCyan$1,
	compatProcessWarning: compatProcessWarning$1,
	compatSetMethod: compatSetMethod$1,
	compatStaged: compatStaged$1,
	compatTemperature: compatTemperature$1,
	compatTitle: compatTitle$1,
	compatUsage: compatUsage$1,
	compute: compute$1,
	contextAction: contextAction$1,
	contextFailed: contextFailed$1,
	controller: controller$1,
	copied: copied$1,
	copyDetails: copyDetails$1,
	copyFailed: copyFailed$1,
	couchApply: couchApply$1,
	couchMemoryTitle: couchMemoryTitle$1,
	couchRestore: couchRestore$1,
	cpuApplyAuto: cpuApplyAuto$1,
	cpuApplyManual: cpuApplyManual$1,
	cpuApplying: cpuApplying$1,
	cpuCause: cpuCause$1,
	cpuCoreLabel: cpuCoreLabel$1,
	cpuCoreLocked: cpuCoreLocked$1,
	cpuCoresSummary: cpuCoresSummary$1,
	cpuDetectHelp: cpuDetectHelp$1,
	cpuDetected: cpuDetected$1,
	cpuEstimatedVid: cpuEstimatedVid$1,
	cpuFrequency: cpuFrequency$1,
	cpuGuidance: cpuGuidance$1,
	cpuHelperUnavailable: cpuHelperUnavailable$1,
	cpuLiveClock: cpuLiveClock$1,
	cpuManual: cpuManual$1,
	cpuManualHelp: cpuManualHelp$1,
	cpuModeBoot: cpuModeBoot$1,
	cpuMonitorApplying: cpuMonitorApplying$1,
	cpuNeedsDetection: cpuNeedsDetection$1,
	cpuNow: cpuNow$1,
	cpuOcTitle: cpuOcTitle$1,
	cpuOnBoot: cpuOnBoot$1,
	cpuOperationFailed: cpuOperationFailed$1,
	cpuPleaseWait: cpuPleaseWait$1,
	cpuPresetBoardAverage: cpuPresetBoardAverage$1,
	cpuPresetMidPoint: cpuPresetMidPoint$1,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum$1,
	cpuScale: cpuScale$1,
	cpuServiceAction: cpuServiceAction$1,
	cpuServiceFailed: cpuServiceFailed$1,
	cpuStatusUnavailable: cpuStatusUnavailable$1,
	cpuTarget: cpuTarget$1,
	cpuTemperature: cpuTemperature$1,
	cpuThermalLimit: cpuThermalLimit$1,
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
	cuKernelAction: cuKernelAction$1,
	cuKernelFailed: cuKernelFailed$1,
	cuKernelManaged: cuKernelManaged$1,
	cuOperationFailed: cuOperationFailed$1,
	current: current$1,
	desktopCode: desktopCode$1,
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
	exitStatus: exitStatus$1,
	external: external$1,
	fan: fan$1,
	fanBalanced: fanBalanced$1,
	fanBoost: fanBoost$1,
	fanCause: fanCause$1,
	fanCurvePoints: fanCurvePoints$1,
	fanDeckyOverride: fanDeckyOverride$1,
	fanDesktopControl: fanDesktopControl$1,
	fanDesktopOverride: fanDesktopOverride$1,
	fanDesktopPresets: fanDesktopPresets$1,
	fanExternalAction: fanExternalAction$1,
	fanExternalFailed: fanExternalFailed$1,
	fanGuidance: fanGuidance$1,
	fanHottest: fanHottest$1,
	fanLivePresets: fanLivePresets$1,
	fanManualControl: fanManualControl$1,
	fanManualShort: fanManualShort$1,
	fanModeCurve: fanModeCurve$1,
	fanModeFirmware: fanModeFirmware$1,
	fanModeFixed: fanModeFixed$1,
	fanModeMix: fanModeMix$1,
	fanOperationFailed: fanOperationFailed$1,
	fanOverview: fanOverview$1,
	fanPresets: fanPresets$1,
	fanPresetsHint: fanPresetsHint$1,
	fanPump: fanPump$1,
	fanPumpFloor: fanPumpFloor$1,
	fanPwmChannel: fanPwmChannel$1,
	fanQuiet: fanQuiet$1,
	fanResume: fanResume$1,
	fanRpmObserved: fanRpmObserved$1,
	fanServiceDrives: fanServiceDrives$1,
	fanSharedFloor: fanSharedFloor$1,
	fanStopped: fanStopped$1,
	fanUnverified: fanUnverified$1,
	fanWiring: fanWiring$1,
	fans: fans$1,
	gameCommunity: gameCommunity$1,
	gameCpuNote: gameCpuNote$1,
	gameCurrent: gameCurrent$1,
	gameNoProfile: gameNoProfile$1,
	gameNotRunning: gameNotRunning$1,
	gameProfileActive: gameProfileActive$1,
	gameProfileApplied: gameProfileApplied$1,
	gameProfileNotApplied: gameProfileNotApplied$1,
	gameProfileRestored: gameProfileRestored$1,
	gameProfileSave: gameProfileSave$1,
	gameProfilesAction: gameProfilesAction$1,
	gameProfilesFailed: gameProfilesFailed$1,
	gameSavedShort: gameSavedShort$1,
	gamesEmpty: gamesEmpty$1,
	gddr6Action: gddr6Action$1,
	gddr6Failed: gddr6Failed$1,
	gddr6LiveButton: gddr6LiveButton$1,
	gddr6LiveLeft: gddr6LiveLeft$1,
	gddr6Monitoring: gddr6Monitoring$1,
	gddr6MonitoringHint: gddr6MonitoringHint$1,
	gddr6Off: gddr6Off$1,
	gddr6PatchButton: gddr6PatchButton$1,
	gddr6PatchConfirm: gddr6PatchConfirm$1,
	gddr6PatchInactive: gddr6PatchInactive$1,
	gddr6PatchOk: gddr6PatchOk$1,
	gddr6PatchTitle: gddr6PatchTitle$1,
	gddr6Patching: gddr6Patching$1,
	gddr6Unavailable: gddr6Unavailable$1,
	governor: governor$1,
	governorConflict: governorConflict$1,
	governorMissing: governorMissing$1,
	governorService: governorService$1,
	governorStopped: governorStopped$1,
	governorUnresponsive: governorUnresponsive$1,
	gpuAction: gpuAction$1,
	gpuActiveRange: gpuActiveRange$1,
	gpuBusyCause: gpuBusyCause$1,
	gpuBusyFailed: gpuBusyFailed$1,
	gpuBusyGuidance: gpuBusyGuidance$1,
	gpuCause: gpuCause$1,
	gpuConflictFailed: gpuConflictFailed$1,
	gpuDbusAction: gpuDbusAction$1,
	gpuDbusCause: gpuDbusCause$1,
	gpuDbusFailed: gpuDbusFailed$1,
	gpuDetails: gpuDetails$1,
	gpuFabricClock: gpuFabricClock$1,
	gpuLive: gpuLive$1,
	gpuMemoryClock: gpuMemoryClock$1,
	gpuOperationFailed: gpuOperationFailed$1,
	gpuRangeAction: gpuRangeAction$1,
	gpuRangeCause: gpuRangeCause$1,
	gpuRangeFailed: gpuRangeFailed$1,
	gpuResets: gpuResets$1,
	gpuResetsHint: gpuResetsHint$1,
	gpuResetsNone: gpuResetsNone$1,
	gpuServiceAction: gpuServiceAction$1,
	gpuServiceFailed: gpuServiceFailed$1,
	gpuSocClock: gpuSocClock$1,
	gpuValidatedRange: gpuValidatedRange$1,
	gpuVerifyFailed: gpuVerifyFailed$1,
	gpuVoltage: gpuVoltage$1,
	gpuVoltageFailed: gpuVoltageFailed$1,
	hardwareAction: hardwareAction$1,
	hardwareFailed: hardwareFailed$1,
	helperAction: helperAction$1,
	helperCause: helperCause$1,
	helperFailed: helperFailed$1,
	hide: hide$1,
	highFrequencyCyanOnly: highFrequencyCyanOnly$1,
	highFrequencyPoints: highFrequencyPoints$1,
	highFrequencyPointsHint: highFrequencyPointsHint$1,
	inputVoltage: inputVoltage$1,
	install: install$1,
	installExactProfile: installExactProfile$1,
	internalAction: internalAction$1,
	internalFailed: internalFailed$1,
	keep: keep$1,
	language: language$1,
	launchCoach: launchCoach$1,
	launchCoachHint: launchCoachHint$1,
	launchCoachNeedsProton: launchCoachNeedsProton$1,
	launchCoachNext: launchCoachNext$1,
	layoutGrid: layoutGrid$1,
	layoutList: layoutList$1,
	likelyCause: likelyCause$1,
	liveRoutingUnchanged: liveRoutingUnchanged$1,
	loadingCpu: loadingCpu$1,
	loadingGpu: loadingGpu$1,
	loadingTopology: loadingTopology$1,
	manualApplyWarning: manualApplyWarning$1,
	memory: memory$1,
	memoryAllocation: memoryAllocation$1,
	memoryAndVideo: memoryAndVideo$1,
	memoryBackingSwap: memoryBackingSwap$1,
	memoryFree: memoryFree$1,
	memoryMonitoring: memoryMonitoring$1,
	memoryVideo: memoryVideo$1,
	mode: mode$1,
	monitoring: monitoring$1,
	more: more$1,
	next: next$1,
	no: no$1,
	noResponseAction: noResponseAction$1,
	noResponseFailed: noResponseFailed$1,
	oberonBusy: oberonBusy$1,
	oberonIdle: oberonIdle$1,
	oberonReady: oberonReady$1,
	operationInProgress: operationInProgress$1,
	panelAppearance: panelAppearance$1,
	panelBack: panelBack$1,
	panelDefaultMonitor: panelDefaultMonitor$1,
	panelEntryView: panelEntryView$1,
	panelHome: panelHome$1,
	panelLastView: panelLastView$1,
	panelMemoryTimeout: panelMemoryTimeout$1,
	panelMinutesLeft: panelMinutesLeft$1,
	panelQuick: panelQuick$1,
	panelResetAppearance: panelResetAppearance$1,
	panelSelected: panelSelected$1,
	panelSensorGroup: panelSensorGroup$1,
	pending: pending$1,
	perGameProfiles: perGameProfiles$1,
	persistent: persistent$1,
	personalization: personalization$1,
	power: power$1,
	privilegeAction: privilegeAction$1,
	privilegeFailed: privilegeFailed$1,
	profileBalanced: profileBalanced$1,
	profileBenchmark: profileBenchmark$1,
	profileGaming: profileGaming$1,
	profileRecovery: profileRecovery$1,
	protocolAction: protocolAction$1,
	protocolCause: protocolCause$1,
	protocolFailed: protocolFailed$1,
	pythonAction: pythonAction$1,
	ramTotal: ramTotal$1,
	ramUsed: ramUsed$1,
	readOnly: readOnly$1,
	refreshInterval: refreshInterval$1,
	refreshIntervalHint: refreshIntervalHint$1,
	remove: remove$1,
	removeGame: removeGame$1,
	reportRecorded: reportRecorded$1,
	reportTarget: reportTarget$1,
	reportsClear: reportsClear$1,
	reportsEmpty: reportsEmpty$1,
	reportsSend: reportsSend$1,
	reportsSendAll: reportsSendAll$1,
	reportsSent: reportsSent$1,
	reportsTab: reportsTab$1,
	requestAction: requestAction$1,
	requestFailed: requestFailed$1,
	restartService: restartService$1,
	restore: restore$1,
	retryGuidance: retryGuidance$1,
	runAutomaticFirst: runAutomaticFirst$1,
	safeCuMinimum: safeCuMinimum$1,
	safeRange: safeRange$1,
	save: save$1,
	savedGames: savedGames$1,
	sensorInventory: sensorInventory$1,
	sensorLayout: sensorLayout$1,
	sensorReading: sensorReading$1,
	serviceNotInstalled: serviceNotInstalled$1,
	serviceRemovedBootProfile: serviceRemovedBootProfile$1,
	serviceRunningBoot: serviceRunningBoot$1,
	serviceRunningNoBoot: serviceRunningNoBoot$1,
	serviceStarting: serviceStarting$1,
	serviceStopped: serviceStopped$1,
	serviceStoppedBoot: serviceStoppedBoot$1,
	settingsTab: settingsTab$1,
	sleepActions: sleepActions$1,
	sleepDescPause: sleepDescPause$1,
	sleepDescS3: sleepDescS3$1,
	sleepDescS4: sleepDescS4$1,
	sleepDiskDesc: sleepDiskDesc$1,
	sleepDiskPlatform: sleepDiskPlatform$1,
	sleepDiskShutdown: sleepDiskShutdown$1,
	sleepDiskStorage: sleepDiskStorage$1,
	sleepEightCores: sleepEightCores$1,
	sleepHibernateDisk: sleepHibernateDisk$1,
	sleepHibernateNow: sleepHibernateNow$1,
	sleepHibernateStatus: sleepHibernateStatus$1,
	sleepInstallHint: sleepInstallHint$1,
	sleepInstant: sleepInstant$1,
	sleepLoading: sleepLoading$1,
	sleepMode: sleepMode$1,
	sleepModePause: sleepModePause$1,
	sleepModeS3: sleepModeS3$1,
	sleepModeS4: sleepModeS4$1,
	sleepModule: sleepModule$1,
	sleepNotInstalled: sleepNotInstalled$1,
	sleepNow: sleepNow$1,
	sleepOff: sleepOff$1,
	sleepPauseNow: sleepPauseNow$1,
	sleepPowerOff: sleepPowerOff$1,
	sleepReady: sleepReady$1,
	sleepRefresh: sleepRefresh$1,
	sleepResumeNow: sleepResumeNow$1,
	sleepShutdownDefault: sleepShutdownDefault$1,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc$1,
	sleepShutdownWake: sleepShutdownWake$1,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc$1,
	sleepStatus: sleepStatus$1,
	sleepTab: sleepTab$1,
	sleepThreads: sleepThreads$1,
	sleepTitle: sleepTitle$1,
	sleepUnlockedWarn: sleepUnlockedWarn$1,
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
	ttmAction: ttmAction$1,
	ttmApply: ttmApply$1,
	ttmApplyDescription: ttmApplyDescription$1,
	ttmCause: ttmCause$1,
	ttmFailed: ttmFailed$1,
	ttmGttOverride: ttmGttOverride$1,
	ttmHelp: ttmHelp$1,
	ttmKernelDefault: ttmKernelDefault$1,
	ttmLegacy: ttmLegacy$1,
	ttmLimit: ttmLimit$1,
	ttmNextBoot: ttmNextBoot$1,
	ttmNow: ttmNow$1,
	ttmReading: ttmReading$1,
	ttmSetElsewhere: ttmSetElsewhere$1,
	ttmSetElsewhereShort: ttmSetElsewhereShort$1,
	ttmTitle: ttmTitle$1,
	ttmUnavailable: ttmUnavailable$1,
	ttmVramPending: ttmVramPending$1,
	unavailable: unavailable$1,
	unchanged: unchanged$1,
	unknownCause: unknownCause$1,
	unlockFrequencies: unlockFrequencies$1,
	usage: usage$1,
	voltageApplyPoints: voltageApplyPoints$1,
	voltageConfirm: voltageConfirm$1,
	voltageCustom: voltageCustom$1,
	voltageDiscard: voltageDiscard$1,
	voltageGovernor: voltageGovernor$1,
	voltageHint: voltageHint$1,
	voltageLab: voltageLab$1,
	voltageNeedsCyan: voltageNeedsCyan$1,
	vramAction: vramAction$1,
	vramApply: vramApply$1,
	vramApplyDescription: vramApplyDescription$1,
	vramCurrentSize: vramCurrentSize$1,
	vramFailed: vramFailed$1,
	vramPartition: vramPartition$1,
	vramPending: vramPending$1,
	vramRebootRequired: vramRebootRequired$1,
	vramTtmConflict: vramTtmConflict$1,
	vramUnavailable: vramUnavailable$1,
	vrmUnavailable: vrmUnavailable$1,
	waitingForSample: waitingForSample$1,
	yes: yes$1
};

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
var backendFailed = "Бекенд плагіна натрапив на неочікувану помилку.";
var board = "Плата";
var boardSetup = "Налаштування плати";
var bootAfterRestart = "Застосується після перезавантаження.";
var bootCh7218Fix = "Виправити чорний екран на CH7218";
var bootCh7218Vrr = "Примусовий VRR на CH7218";
var bootCuWarning = "Спочатку вимкніть службу CU Live Manager. Використовуйте цей параметр лише якщо плата стабільно працює з 40 обчислювальними блоками.";
var bootDisableHdmi21 = "Вимкнути HDMI 2.1 і DSC";
var bootDisableMitigations = "Вимкнути захисні заходи процесора";
var bootDisableRelink = "Вимкнути відновлення зображення";
var bootDisableSmt = "Вимкнути SMT";
var bootDistro = "Дистрибутив";
var bootDynamicUma = "Динамічна UMA";
var bootDynamicUmaOptout = "Вимкнути патч динамічної UMA 512 МіБ";
var bootExternal = "Налаштовано поза Control Center";
var bootForceDsc = "Примусовий DSC на VMM7100";
var bootGddr6 = "Завантажувати датчик GDDR6 під час запуску";
var bootGddr6Warning = "Датчик GDDR6 використовує ту саму поштову скриньку SMU, що й Cyan у режимі SMU.";
var bootHdr10 = "Фіксовані дані HDR10+ (експериментально)";
var bootHdrFormat = "54 шістнадцяткові цифри, починаючи з 8b8490.";
var bootIntelIommu = "Прапорець Intel IOMMU (Anti-cheat / EAC)";
var bootIntelIommuWarning = "Додає intel_iommu=on у параметри ядра. Обладнання AMD ігнорує цей прапорець, але Easy Anti-Cheat (наприклад, Fortnite) вимагає його наявності під час завантаження. Зміна набуде чинності після перезавантаження і може бути скасована в Control Center.";
var bootInvalidValue = "Перевірте формат параметра.";
var bootIommu = "Суворий режим IOMMU (Anti-cheat / EAC)";
var bootIommuWarning = "Додає iommu.passthrough=0 у параметри ядра, що вимагається Easy Anti-Cheat (наприклад, Fortnite) у Linux. Переконайтеся, що фікс IOMMU GPU від Ciphay встановлено, щоб GPU BC-250 залишався в режимі identity. Зміна набуде чинності після перезавантаження і може бути скасована в Control Center.";
var bootIsUnsupported = "Недоступно в поточному ядрі";
var bootKexec = "Вимкнути kexec під час завантаження (Anti-cheat / EAC)";
var bootKexecWarning = "Додає sysctl.kernel.kexec_load_disabled=1 до командного рядка ядра, щоб запущене ядро не можна було замінити через kexec. Вимагається Easy Anti-Cheat (наприклад, Fortnite) у Linux. Зміна набуває чинності після перезавантаження і може бути скасована в Control Center.";
var bootLoader = "Завантажувач";
var bootLoading = "Перевірка параметрів завантаження…";
var bootLockdown = "Блокування ядра · integrity (Anti-cheat / EAC)";
var bootLockdownWarning = "Додає lockdown=integrity у параметри ядра для блокування непідписаних змін ядра, що вимагається Easy Anti-Cheat (наприклад, Fortnite) у Linux. Примітка: поки режим активний, прямий запис через flashrom заблоковано до його вимкнення. Зміна набуде чинності після перезавантаження і може бути скасована в Control Center.";
var bootLsm = "Стек BPF LSM (Ubuntu 26.04 або старіша · EAC)";
var bootLsmWarning = "Додає lsm=landlock,lockdown,yama,integrity,apparmor,bpf у параметри ядра. Easy Anti-Cheat Linux v2 вимагає цього в Ubuntu 26.04 або старіших разом із lockdown=integrity, iommu.passthrough=0 і sysctl.kernel.kexec_load_disabled=1. Зміна набуде чинності після перезавантаження і може бути скасована в Control Center.";
var bootMastag = "Параметри ядра MastaG";
var bootMitigationsWarning = "Вимкнення захисних заходів знижує захист від вразливостей процесора.";
var bootMuteMessages = "Приховати повідомлення завантаження";
var bootNonHws = "Використовувати планувальник GPU без HWS";
var bootNvmePollQueues = "Черги опитування NVMe (сон S3)";
var bootParameters = "Параметри завантаження";
var bootPendingRestart = "Очікує на перезавантаження";
var bootRecheck = "Оновити параметри завантаження";
var bootRelink = "Відновити зображення під час завантаження";
var bootRestoreDefault = "Відновити типове значення";
var bootSmtLive = "SMT зараз (поточна сесія)";
var bootSmtLiveNote = "Миттєво перемикає багатопотоковість SMT без перезавантаження; скидається під час наступного запуску.";
var bootSmuGuard = "Захистити SMU під час завантаження";
var bootUnlockCu = "Розблокувати 40 обчислювальних блоків";
var bootUnsupported = "Ця конфігурація завантаження тут не підтримується. Перевірте параметри в режимі робочого столу.";
var bootWgpFormat = "Чотири шістнадцяткові маски, наприклад 0x1,0x1,0x1,0x1.";
var bootWgpMask = "Вибіркова маска CU";
var busyAction = "Дочекайтеся завершення поточної операції, оновіть і повторіть спробу.";
var busyCause = "Попереднє натискання, робочий процес на робочому столі або зовнішній набір інструментів усе ще утримують апаратне блокування.";
var busyFailed = "Інша операція BC250 все ще виконується.";
var cancel = "Скасувати";
var channel = "Канал PWM";
var close = "Відхилити";
var communityAppliedAll = "Налаштування спільноти застосовано для {game}.";
var communityAppliedLaunch = "Параметри запуску цієї гри в Steam оновлено.";
var communityAppliedProton = "Вибрано версію Proton: {tool}.";
var communityAppliedRadv = "Правило RADV у ~/.drirc активне";
var communityApplyAll = "Apply fix";
var communityApplyLaunch = "Apply launch";
var communityApplyProton = "Set Proton";
var communityBackToList = "All games";
var communityFrameGen = "Frame Gen";
var communityFrameGenOn = "Увімк.";
var communityMastagHint = "MastaG Proton автоматично застосовує відповідні налаштування під час запуску гри.";
var communityMastagTitle = "Набір налаштувань MastaG Proton";
var communityModeAll = "All";
var communityModeAuto = "Auto";
var communityModeMatching = "Match";
var communityModeOff = "Off";
var communityNoCompatibleInstalled = "Встановлених ігор Steam поки немає в цих каталогах.";
var communityOverlayChoice = "Зберегти вибір у накладці";
var communityPresets = "Community presets";
var communityPresetsEmpty = "Для цієї гри не знайдено набору налаштувань спільноти.";
var communityPresetsNotLoaded = "Каталоги ще не завантажено. Оновіть їх, щоб перевірити налаштування MastaG і спільноти.";
var communityPresetsPartial = "Частину каталогів не оновлено: {sources}. Збережено дані з кешу.";
var communityPresetsRefresh = "Refresh catalogs";
var communityPresetsRefreshing = "Refreshing…";
var communityPresetsUpdated = "Catalogs updated.";
var communityRestore = "Reset fix";
var communityRestored = "Налаштування спільноти для цієї гри скинуто.";
var communitySelectInstalled = "Встановлені сумісні ігри";
var communitySteamApiUnavailable = "Інтерфейс Steam тут недоступний. Правило RADV збережено. Застосуйте параметри Steam у режимі стільниці.";
var communityUpscaler = "Масштабування";
var compatApply = "Застосувати сумісність";
var compatConfirm = "Cyan перезапуститься, щоб застосувати це. Якщо він відповідав, поточний діапазон частот буде відновлено.";
var compatFixFrequency = "Виправити частоти";
var compatFixMetrics = "Виправити метрики";
var compatHint = "Торкайтеся цього лише якщо показники вище виглядають неправильно.";
var compatNeedsCyan = "Встановіть Cyan (або зупиніть Oberon) у режимі робочого столу, щоб змінити це.";
var compatProcessWarning = "Читання process перебирає кожен відкритий файл кожної програми. Поки відкрита гра, Cyan перестає відповідати: діапазон, точки +2000 МГц і лабораторія напруги не працюють, доки гра не закриється. busy-flag — типове значення.";
var compatSetMethod = "Метод governor";
var compatStaged = "Cyan не запущено: зміну буде збережено, і Cyan перезапуститься з нею (якщо увімкнено) або застосує її під час наступного запуску.";
var compatTemperature = "Зчитування температури";
var compatTitle = "Сумісність";
var compatUsage = "Зчитування навантаження";
var compute = "ОБЧИСЛЮВАЛЬНІ БЛОКИ";
var contextAction = "На цій системі використовуйте BC250 Control Center у робочому режимі.";
var contextFailed = "Ця система не може запустити Quick Access.";
var controller = "Контролер";
var copied = "Подробиці скопійовано";
var copyDetails = "Копіювати подробиці";
var copyFailed = "Копіювання тут недоступне";
var couchApply = "Застосувати профіль";
var couchMemoryTitle = "Профілі пам’яті Couch 250";
var couchRestore = "Відновити попередні налаштування";
var cpuApplyAuto = "Застосувати OC · автоматичний масштаб";
var cpuApplyManual = "Застосувати OC · ручну шкалу";
var cpuApplying = "Застосування розгону CPU";
var cpuCause = "Детектор, залежність від стресу, помічник SMU або вибраний профіль не завершилися безпечно.";
var cpuCoreLabel = "Ядро";
var cpuCoreLocked = "Заблоковано";
var cpuCoresSummary = "{active}/{total} ядер · {threads} потоків";
var cpuDetectHelp = "Калібрує під навантаженням і застосовує точний результат";
var cpuDetected = "Виявлена конфігурація";
var cpuEstimatedVid = "Розрахунковий VID";
var cpuFrequency = "Цільова частота";
var cpuGuidance = "Перегляньте перевірений профіль у режимі настільного комп’ютера.";
var cpuHelperUnavailable = "Захищений помічник CPU недоступний.";
var cpuLiveClock = "Жива частота";
var cpuManual = "Ручна шкала";
var cpuManualHelp = "Потрібне автоматичне виявлення на цій частоті";
var cpuModeBoot = "Служба запуску";
var cpuMonitorApplying = "Зачекайте: розгін CPU до {target} МГц застосовується й перевіряється навантаженням. Стежте за температурами.";
var cpuNeedsDetection = "Запустіть тимчасове виявлення перед застосуванням або збереженням профілю.";
var cpuNow = "Поточна частота";
var cpuOcTitle = "Розгін";
var cpuOnBoot = "Застосовується під час запуску";
var cpuOperationFailed = "Не вдалося виконати операцію CPU.";
var cpuPleaseWait = "Будь ласка, зачекайте · тест виконується";
var cpuPresetBoardAverage = "Середня плата";
var cpuPresetMidPoint = "Середина";
var cpuPresetSafeMaximum = "Безпечний максимум";
var cpuScale = "Шкала SMU";
var cpuServiceAction = "Встановлюйте її лише після того, як точний профіль пройшов живий тест у цьому завантаженні.";
var cpuServiceFailed = "Служба завантаження CPU не змінилася.";
var cpuStatusUnavailable = "Неможливо прочитати стан захищеного CPU.";
var cpuTarget = "Ціль";
var cpuTemperature = "Температура";
var cpuThermalLimit = "Тепловий ліміт";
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
var cuKernelAction = "Вимкніть розблокування CU в ядрі в робочому режимі, щоб змінювати маршрутизацію тут.";
var cuKernelFailed = "Обчислювальними блоками керує ядро.";
var cuKernelManaged = "Ядро BC-250 керує обчислювальними блоками (bc250_cc_write_mode=3) і розблокувало їх усі під час завантаження. Ця вкладка лише для читання; вимкніть розблокування CU ядром у режимі робочого столу, щоб змінити маршрутизацію.";
var cuOperationFailed = "Не вдалося виконати операцію CU.";
var current = "ПОТОЧНЕ";
var desktopCode = "Код робочого режиму";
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
var exitStatus = "Код виходу";
var external = "Топологія змінена за межами швидкого доступу.";
var fan = "ВЕНТИЛЯТОР";
var fanBalanced = "Збалансований";
var fanBoost = "Посилений";
var fanCause = "Драйвер NCT, маршрут hwmon, канал PWM або зворотне записування недоступні.";
var fanCurvePoints = "Крива · {count} точок";
var fanDeckyOverride = "Тимчасове керування Decky";
var fanDesktopControl = "Керування зі стільниці";
var fanDesktopOverride = "Ручна зміна зі стільниці";
var fanDesktopPresets = "Профілі стільниці";
var fanExternalAction = "Спершу поверніть керування на сторінці «Вентилятори» в робочому режимі.";
var fanExternalFailed = "Вентилятор передано іншій програмі.";
var fanGuidance = "Поверніть канал до автоматичного режиму та повторіть спробу.";
var fanHottest = "Найгарячіший датчик";
var fanLivePresets = "Тимчасові профілі";
var fanManualControl = "Ручне керування ШІМ";
var fanManualShort = "Ручний ШІМ";
var fanModeCurve = "Крива";
var fanModeFirmware = "BIOS";
var fanModeFixed = "Фіксована";
var fanModeMix = "Суміш";
var fanOperationFailed = "Помилка роботи вентилятора.";
var fanOverview = "Огляд";
var fanPresets = "Пресети";
var fanPresetsHint = "Кожен пресет задає всі активні системні вентилятори разом, але ніколи PWM2 чи роз'єм, позначений як помпа. Швидкості починаються з 20 %.";
var fanPump = "Помпа";
var fanPumpFloor = "Цей роз'єм живить помпу: вона ніколи не працює нижче 30 %.";
var fanPwmChannel = "Роз’єми вентиляторів";
var fanQuiet = "Тихий";
var fanResume = "Відновити службу вентиляторів";
var fanRpmObserved = "RPMспостерігається";
var fanServiceDrives = "Цим роз'ємом керує служба вентиляторів робочого столу. Швидкість, задана тут, призупиняє її до відновлення.";
var fanSharedFloor = "Для фіксованої швидкості Decky використовує щонайменше 20%.";
var fanStopped = "Вентилятор зупинено";
var fanUnverified = "проводка неперевірена";
var fanWiring = "PWM 2 є каналом за замовчуванням; перевірте електропроводку насоса/вентилятора перед застосуванням ручної швидкості.";
var fans = "Вентилятори";
var gameCommunity = "Спільнота";
var gameCpuNote = "CPU зберігає поточне налаштування: її розгін вважається надійним лише після стрес-тесту, який не можна запускати під час кожного старту гри.";
var gameCurrent = "У грі";
var gameNoProfile = "Без профілю: використовуються поточні налаштування";
var gameNotRunning = "Запустіть гру, щоб призначити їй власний профіль GPU та вентиляторів.";
var gameProfileActive = "АКТИВНИЙ";
var gameProfileApplied = "Профіль гри застосовано";
var gameProfileNotApplied = "Профіль гри не застосовано";
var gameProfileRestored = "Попередні налаштування відновлено";
var gameProfileSave = "Зберегти для цієї гри";
var gameProfilesAction = "Видаліть гру, у яку більше не граєте, і збережіть знову.";
var gameProfilesFailed = "Профіль для гри не збережено.";
var gameSavedShort = "Збережені";
var gamesEmpty = "Збережених ігор поки немає.";
var gddr6Action = "Потрібні прошивка P3.0 і регулятор GPU, який уже повністю запустився.";
var gddr6Failed = "Патч температури GDDR6 не застосовано.";
var gddr6LiveButton = "Моніторинг наживо";
var gddr6LiveLeft = "Наживо · лишилося {minutes} хв";
var gddr6Monitoring = "Моніторинг GDDR6";
var gddr6MonitoringHint = "Читає через SMU температуру кожного чипа пам'яті, поки ввімкнений, не довше 10 хвилин; потім вимикається сам, як у застосунку для робочого столу. SMU ділять governor GPU і розгін CPU.";
var gddr6Off = "Моніторинг вимкнено";
var gddr6PatchButton = "Застосувати патч GDDR6 (цей запуск)";
var gddr6PatchConfirm = "Записує в SMU перевірений патч bc250-memory-temperature, щоб до наступного перезавантаження можна було читати температури пам'яті. Його отримано зворотною розробкою, і, за словами автора, він не повністю перевірений: неправильний стан може порушити роботу GDDR6 і спричинити нестабільність або зависання. Лише для прошивки P3.0; чекає, якщо governor GPU запускається.";
var gddr6PatchInactive = "Патч GDDR6 не застосовано в цьому запуску.";
var gddr6PatchOk = "Застосувати патч";
var gddr6PatchTitle = "Застосувати патч температури GDDR6?";
var gddr6Patching = "Застосовується патч GDDR6…";
var gddr6Unavailable = "Не виявлено · спочатку застосуйте патч SMU в режимі робочого столу.";
var governor = "Governor";
var governorConflict = "Cyan і Oberon активні. Зупиніть один у режимі робочого столу.";
var governorMissing = "Увімкніть Cyan або Oberon у режимі робочого столу.";
var governorService = "Служба регулятора";
var governorStopped = "Служба governor не запущена. Скористайтеся «Увімкнути службу» нижче.";
var governorUnresponsive = "Cyan не відповідає (читання навантаження \"process\" блокує його під час гри). Керування діапазоном не працюватиме, доки він не відповість; перемкніть читання навантаження на busy-flag.";
var gpuAction = "Оновіть статус GPU та перевірте активний регулятор у режимі настільного комп’ютера.";
var gpuActiveRange = "Активний діапазон";
var gpuBusyCause = "GPU не перебуває в стані очікування, необхідному для цієї зміни Oberon.";
var gpuBusyFailed = "GPU не перебуває в простої.";
var gpuBusyGuidance = "Зачекайте, доки GPU повернеться до 1000 МГц, а потім повторіть спробу.";
var gpuCause = "Активний регулятор або поточний стан апаратного забезпечення не підтвердив запитану зміну.";
var gpuConflictFailed = "Cyan і Oberon активні одночасно.";
var gpuDbusAction = "У режимі настільного комп’ютера залиште один регулятор активним і зачекайте, доки D-Bus покаже Підключено.";
var gpuDbusCause = "Cyan зупинено, все ще запускається, неправильно налаштований або конфліктує з Oberon.";
var gpuDbusFailed = "Елементи керування GPU не готові.";
var gpuDetails = "Подробиці";
var gpuFabricClock = "Частота fabric";
var gpuLive = "Живий GPU";
var gpuMemoryClock = "Частота пам'яті";
var gpuOperationFailed = "Не вдалося виконати операцію GPU.";
var gpuRangeAction = "Оновіть і виберіть один із профілів GPU або безпечних точок, які зараз відображаються.";
var gpuRangeCause = "Запитана точка знаходиться за межами безпечної таблиці, про яку повідомляє активний губернатор.";
var gpuRangeFailed = "Вибраний діапазон GPU зараз не підтримується.";
var gpuResets = "Скидання GPU";
var gpuResetsHint = "Журнал ядра показує, що GPU зависав від запуску системи. Подробиці — у розділі GPU › Подробиці.";
var gpuResetsNone = "Немає від запуску";
var gpuServiceAction = "У робочому режимі залиште ввімкненим лише один регулятор і перевірте стан його служби.";
var gpuServiceFailed = "Служба регулятора GPU не змінилася.";
var gpuSocClock = "Частота SoC";
var gpuValidatedRange = "Перевірений діапазон";
var gpuVerifyFailed = "GPU не підтвердив зміну.";
var gpuVoltage = "Напруга";
var gpuVoltageFailed = "Криву напруги GPU не змінено.";
var hardwareAction = "Перезавантажтеся з ядром BC250 і перевірте, що GPU (1002:13fe) є у списку.";
var hardwareFailed = "Обладнання BC-250 не виявлено.";
var helperAction = "Повторно встановіть BC250 Control Center із робочого режиму та відновіть Quick Access.";
var helperCause = "Помічник відсутній, має неправильне право власності або може бути змінений іншим користувачем.";
var helperFailed = "Захищений помічник BC250 відсутній або небезпечний.";
var hide = "Приховати деталі";
var highFrequencyCyanOnly = "Доступно лише коли активний governor Cyan.";
var highFrequencyPoints = "TOML-точки понад 2000 МГц";
var highFrequencyPointsHint = "Експериментально. Стабільність не гарантована, можливий збій екрана або системи. Це редагує лише файл TOML і не змінює активний діапазон GPU.";
var inputVoltage = "Вхід";
var install = "Установити службу";
var installExactProfile = "Буде встановлено лише точний профіль, застосований і перевірений під час цього завантаження.";
var internalAction = "Повторіть спробу один раз; якщо помилка повториться, скопіюйте подробиці для підтримки.";
var internalFailed = "Помічник несподівано зупинився.";
var keep = "Тримайте ціль";
var language = "Мова";
var launchCoach = "Помічник першого запуску";
var launchCoachHint = "Пропонує налаштувати сумісну гру під час першого запуску.";
var launchCoachNeedsProton = "Щоб скористатися цими графічними параметрами, виберіть встановлений Proton від MastaG.";
var launchCoachNext = "Збережені параметри набудуть чинності під час наступного запуску гри.";
var layoutGrid = "Сітка";
var layoutList = "Список";
var likelyCause = "Ймовірна причина";
var liveRoutingUnchanged = "Живий маршрут не зміниться.";
var loadingCpu = "Читання помічника CPU та телеметрії…";
var loadingGpu = "Читання стану GPU…";
var loadingTopology = "Читання топології WGP…";
var manualApplyWarning = "Перевіряється навантаженням, як на робочому столі: кроки по 100 МГц до знайденої частоти з цією шкалою (близько 1–2 хв). Якщо крок не пройдено, відновлюється знайдений профіль. Стежте за температурою перед встановленням служби.";
var memory = "ПАМ'ЯТЬ";
var memoryAllocation = "Розподіл";
var memoryAndVideo = "Пам'ять і відео";
var memoryBackingSwap = "Підкачка на диску";
var memoryFree = "Доступно";
var memoryMonitoring = "Моніторинг пам'яті";
var memoryVideo = "Графіка";
var mode = "Режим";
var monitoring = "Моніторинг";
var more = "Більше частот";
var next = "Наступний крок";
var no = "Ні";
var noResponseAction = "Закрийте й знову відкрийте Quick Access; якщо помилка повториться, перезапустіть Decky Loader.";
var noResponseFailed = "Бекенд плагіна не відповів.";
var oberonBusy = "Зачекайте, поки GPU повернеться до 1000 МГц";
var oberonIdle = "Зміни тільки в режимі холостого ходу";
var oberonReady = "Готовий до змін";
var operationInProgress = "Виконується операція; стан GPU/CU відновиться після завершення.";
var panelAppearance = "Вигляд";
var panelBack = "Назад";
var panelDefaultMonitor = "Початкова група датчиків";
var panelEntryView = "Під час відкриття швидкого доступу";
var panelHome = "Головне меню";
var panelLastView = "Остання сторінка";
var panelMemoryTimeout = "Тривалість опитування GDDR6";
var panelMinutesLeft = "Залишилося {minutes} хв";
var panelQuick = "Швидкий доступ";
var panelResetAppearance = "Скинути оформлення";
var panelSelected = "Вибрано";
var panelSensorGroup = "Група датчиків";
var pending = "в очікуванні";
var perGameProfiles = "Профілі для ігор";
var persistent = "Постійно";
var personalization = "Персоналізація";
var power = "ЖИВЛЕННЯ";
var privilegeAction = "Перезапустіть Decky Loader; якщо помилка повториться, перевстановіть Quick Access із робочого режиму.";
var privilegeFailed = "Quick Access працює без прав root.";
var profileBalanced = "Баланс";
var profileBenchmark = "Бенчмарк";
var profileGaming = "Ігровий";
var profileRecovery = "Відновлення";
var protocolAction = "Відновіть швидкий доступ у режимі робочого столу, а потім перезапустіть Decky Loader.";
var protocolCause = "Лише частина BC250 Control Center була оновлена, або Decky продовжував працювати старіший процес плагіна.";
var protocolFailed = "Швидкий доступ і його помічник є різними версіями.";
var pythonAction = "Помічнику потрібен Python 3.11 або новіший; оновіть систему й перевстановіть із робочого режиму.";
var ramTotal = "Всього ОЗП";
var ramUsed = "Використано ОЗП";
var readOnly = "лише читання";
var refreshInterval = "Інтервал оновлення";
var refreshIntervalHint = "Визначає, як часто оновлюються вкладка моніторингу та датчики GDDR6. Не впливає на швидкість застосування змін.";
var remove = "Видалити службу";
var removeGame = "Видалити";
var reportRecorded = "Записано";
var reportTarget = "Дія / ціль";
var reportsClear = "Очистити";
var reportsEmpty = "Помилок не записано.";
var reportsSend = "Надіслати звіт";
var reportsSendAll = "Надіслати всі";
var reportsSent = "Звіт надіслано: {id}";
var reportsTab = "Звіти";
var requestAction = "Закрийте й знову відкрийте Quick Access, потім виберіть одне з показаних значень.";
var requestFailed = "Панель запросила значення, яке не пропонується.";
var restartService = "Перезапустити службу";
var restore = "Відновити поточний стан";
var retryGuidance = "Зачекайте кілька секунд і повторіть спробу.";
var runAutomaticFirst = "Спочатку запустіть автоматичне масштабування";
var safeCuMinimum = "Швидкий доступ зберігає мінімум 24 CU.";
var safeRange = "перевірений діапазон";
var save = "Зберегти вибір";
var savedGames = "Збережені ігри";
var sensorInventory = "Датчики ядра";
var sensorLayout = "Вигляд датчиків";
var sensorReading = "Зчитування датчиків…";
var serviceNotInstalled = "Службу регулятора не встановлено. Підготуйте її в режимі робочого столу.";
var serviceRemovedBootProfile = "Сервіс видалено; виявлений профіль залишається доступним під час цього завантаження.";
var serviceRunningBoot = "Працює · запускається під час завантаження";
var serviceRunningNoBoot = "Працює · не ввімкнена під час завантаження";
var serviceStarting = "Запуск або збій запуску · повтор";
var serviceStopped = "Зупинена · вимкнена під час завантаження";
var serviceStoppedBoot = "Зупинена · ввімкнена під час завантаження";
var settingsTab = "Налаштування";
var sleepActions = "ШВИДКІ ДІЇ";
var sleepDescPause = "Швидка пауза: призупиняє гру (SIGSTOP), вимикає звук, переводить телевізор у режим очікування та сповільнює вентилятори (захист за 65 °C). Миттєве відновлення зі збереженням усіх ядер.";
var sleepDescS3 = "ACPI S3 (~10 Вт): перехід у сон менш ніж за 1 с, пробудження приблизно за 6–15 с. Гра й сеанс зберігаються.";
var sleepDescS4 = "Гібернація S4 (~5,5 Вт): зберігає вміст ОЗП на диск і вимикає систему. Усі розблоковані ядра залишаються доступними.";
var sleepDiskDesc = "Виберіть «Вимкнення», якщо в режимі «Платформа» (ACPI) після гібернації вентилятори або світлодіоди залишаються ввімкненими.";
var sleepDiskPlatform = "Платформа";
var sleepDiskShutdown = "Вимкнення";
var sleepDiskStorage = "На диск";
var sleepEightCores = "8 ядер";
var sleepHibernateDisk = "ВИМКНЕННЯ ПІСЛЯ ГІБЕРНАЦІЇ S4";
var sleepHibernateNow = "Гібернація (S4)";
var sleepHibernateStatus = "Гібернація S4";
var sleepInstallHint = "Встановіть його через BC250 Control Center → Додаткові налаштування → Сумісність → Система.";
var sleepInstant = "Миттєво";
var sleepLoading = "Перевірка режиму сну…";
var sleepMode = "РЕЖИМ КНОПКИ СНУ";
var sleepModePause = "Пауза";
var sleepModeS3 = "S3";
var sleepModeS4 = "S4";
var sleepModule = "Модуль bc250_pm";
var sleepNotInstalled = "Службу сну не встановлено";
var sleepNow = "Перейти в сон";
var sleepOff = "Вимкнено";
var sleepPauseNow = "Швидка пауза";
var sleepPowerOff = "ПОВЕДІНКА ПІД ЧАС ВИМКНЕННЯ";
var sleepReady = "Готово";
var sleepRefresh = "Оновити стан";
var sleepResumeNow = "Відновити після паузи";
var sleepShutdownDefault = "Звичайне";
var sleepShutdownDefaultDesc = "Звичайне вимкнення S5 з вимкненим пробудженням через GPE, щоб запобігти самовільному ввімкненню.";
var sleepShutdownWake = "Пробудження через USB";
var sleepShutdownWakeDesc = "Використовує S4 із zram (~5 Вт). Плату можна ввімкнути дротовим геймпадом або приймачем 2,4 ГГц у синьому порту USB 3.0.";
var sleepStatus = "ГОТОВНІСТЬ ПІСЛЯ ЗАВАНТАЖЕННЯ";
var sleepTab = "Сон";
var sleepThreads = "Потоки ЦП";
var sleepTitle = "ВБУДОВАНИЙ РЕЖИМ СНУ";
var sleepUnlockedWarn = "Коли розблоковано 8 ядер, після пробудження з S3 до перезавантаження доступні лише 6. Щоб зберегти всі 8, скористайтеся S4 або швидкою паузою.";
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
var ttmAction = "Прочитайте причину в розділі «Ліміт пам'яті GPU» і повторіть, коли завантажувач або rpm-ostree звільняться.";
var ttmApply = "Застосувати ліміт";
var ttmApplyDescription = "Зберігається як параметр завантаження ядра — той самий, що використовує застосунок для робочого столу. У Bazzite rpm-ostree створює нове розгортання, це може тривати хвилину.";
var ttmCause = "Ця система не може зберегти параметр завантаження, інший інструмент уже задав ліміт, або завантажувач чи rpm-ostree відхилили зміну.";
var ttmFailed = "Не вдалося змінити ліміт пам'яті GPU.";
var ttmGttOverride = "Задано amdgpu.gttsize={value}, він перекриває цей ліміт; спершу видаліть його.";
var ttmHelp = "Скільки системної пам'яті GPU може використовувати понад VRAM (GTT). Ігри, яким бракує VRAM, використовують її.";
var ttmKernelDefault = "Типово ядра";
var ttmLegacy = "Старіша версія Control Center знову задає ліміт під час кожного завантаження; застосуйте або скиньте його один раз, щоб перенести в параметр завантаження.";
var ttmLimit = "Ліміт TTM";
var ttmNextBoot = "Наступне завантаження";
var ttmNow = "GTT зараз";
var ttmReading = "Читання ліміту пам'яті GPU…";
var ttmSetElsewhere = "Цей ліміт задано поза Control Center, і він лишається без змін.";
var ttmSetElsewhereShort = "задано ззовні";
var ttmTitle = "ЛІМІТ ПАМ'ЯТІ GPU";
var ttmUnavailable = "У цій системі не можна задати ліміт пам'яті GPU.";
var ttmVramPending = "Очікує новий розмір VRAM: після наступного завантаження лишиться {size} системної пам'яті, тому більші ліміти не пропонуються.";
var unavailable = "недоступний";
var unchanged = "Без змін";
var unknownCause = "Швидкий доступ отримав помилку, яка ще не відповідає відомому компоненту.";
var unlockFrequencies = "Розблокувати частоти";
var usage = "Завантаження";
var voltageApplyPoints = "Застосувати точки";
var voltageConfirm = "Губернатор Cyan перезапуститься, щоб прочитати нову криву, потім поточний діапазон частот буде відновлено. Перевірте стабільність, перш ніж на неї покладатися.";
var voltageCustom = "Власна";
var voltageDiscard = "Скасувати";
var voltageGovernor = "Governor";
var voltageHint = "Підвищує напругу лише для точок від 2000 МГц. Нижче можна змінювати одну точку кроком 5 мВ; значення губернатора — нижня межа.";
var voltageLab = "Лабораторія напруги";
var voltageNeedsCyan = "Запустіть губернатор Cyan, щоб змінити криву напруги.";
var vramAction = "Виберіть один із запропонованих розмірів; якщо помилка повториться, застосуйте його з робочого режиму.";
var vramApply = "Застосувати VRAM";
var vramApplyDescription = "Записує обсяг VRAM безпосередньо в CMOS. Тактова частота та таймінги пам'яті не змінюються.";
var vramCurrentSize = "Поточний розмір";
var vramFailed = "Не вдалося змінити розмір VRAM.";
var vramPartition = "РОЗДІЛ VRAM";
var vramPending = "Зміна очікує";
var vramRebootRequired = "Набуває чинності після наступного перезавантаження.";
var vramTtmConflict = "Ліміт пам'яті GPU на наступне завантаження ({limit}) більший за {size} системної пам'яті, які лишає цей розмір VRAM. Потім зменште ліміт.";
var vramUnavailable = "Розбиття VRAM недоступне в цій системі.";
var vrmUnavailable = "Не виявлено · див. посібник із датчика живлення.";
var waitingForSample = "Очікування показань";
var yes = "Так";
var uk = {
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
	backendFailed: backendFailed,
	board: board,
	boardSetup: boardSetup,
	bootAfterRestart: bootAfterRestart,
	bootCh7218Fix: bootCh7218Fix,
	bootCh7218Vrr: bootCh7218Vrr,
	bootCuWarning: bootCuWarning,
	bootDisableHdmi21: bootDisableHdmi21,
	bootDisableMitigations: bootDisableMitigations,
	bootDisableRelink: bootDisableRelink,
	bootDisableSmt: bootDisableSmt,
	bootDistro: bootDistro,
	bootDynamicUma: bootDynamicUma,
	bootDynamicUmaOptout: bootDynamicUmaOptout,
	bootExternal: bootExternal,
	bootForceDsc: bootForceDsc,
	bootGddr6: bootGddr6,
	bootGddr6Warning: bootGddr6Warning,
	bootHdr10: bootHdr10,
	bootHdrFormat: bootHdrFormat,
	bootIntelIommu: bootIntelIommu,
	bootIntelIommuWarning: bootIntelIommuWarning,
	bootInvalidValue: bootInvalidValue,
	bootIommu: bootIommu,
	bootIommuWarning: bootIommuWarning,
	bootIsUnsupported: bootIsUnsupported,
	bootKexec: bootKexec,
	bootKexecWarning: bootKexecWarning,
	bootLoader: bootLoader,
	bootLoading: bootLoading,
	bootLockdown: bootLockdown,
	bootLockdownWarning: bootLockdownWarning,
	bootLsm: bootLsm,
	bootLsmWarning: bootLsmWarning,
	bootMastag: bootMastag,
	bootMitigationsWarning: bootMitigationsWarning,
	bootMuteMessages: bootMuteMessages,
	bootNonHws: bootNonHws,
	bootNvmePollQueues: bootNvmePollQueues,
	bootParameters: bootParameters,
	bootPendingRestart: bootPendingRestart,
	bootRecheck: bootRecheck,
	bootRelink: bootRelink,
	bootRestoreDefault: bootRestoreDefault,
	bootSmtLive: bootSmtLive,
	bootSmtLiveNote: bootSmtLiveNote,
	bootSmuGuard: bootSmuGuard,
	bootUnlockCu: bootUnlockCu,
	bootUnsupported: bootUnsupported,
	bootWgpFormat: bootWgpFormat,
	bootWgpMask: bootWgpMask,
	busyAction: busyAction,
	busyCause: busyCause,
	busyFailed: busyFailed,
	cancel: cancel,
	channel: channel,
	close: close,
	communityAppliedAll: communityAppliedAll,
	communityAppliedLaunch: communityAppliedLaunch,
	communityAppliedProton: communityAppliedProton,
	communityAppliedRadv: communityAppliedRadv,
	communityApplyAll: communityApplyAll,
	communityApplyLaunch: communityApplyLaunch,
	communityApplyProton: communityApplyProton,
	communityBackToList: communityBackToList,
	communityFrameGen: communityFrameGen,
	communityFrameGenOn: communityFrameGenOn,
	communityMastagHint: communityMastagHint,
	communityMastagTitle: communityMastagTitle,
	communityModeAll: communityModeAll,
	communityModeAuto: communityModeAuto,
	communityModeMatching: communityModeMatching,
	communityModeOff: communityModeOff,
	communityNoCompatibleInstalled: communityNoCompatibleInstalled,
	communityOverlayChoice: communityOverlayChoice,
	communityPresets: communityPresets,
	communityPresetsEmpty: communityPresetsEmpty,
	communityPresetsNotLoaded: communityPresetsNotLoaded,
	communityPresetsPartial: communityPresetsPartial,
	communityPresetsRefresh: communityPresetsRefresh,
	communityPresetsRefreshing: communityPresetsRefreshing,
	communityPresetsUpdated: communityPresetsUpdated,
	communityRestore: communityRestore,
	communityRestored: communityRestored,
	communitySelectInstalled: communitySelectInstalled,
	communitySteamApiUnavailable: communitySteamApiUnavailable,
	communityUpscaler: communityUpscaler,
	compatApply: compatApply,
	compatConfirm: compatConfirm,
	compatFixFrequency: compatFixFrequency,
	compatFixMetrics: compatFixMetrics,
	compatHint: compatHint,
	compatNeedsCyan: compatNeedsCyan,
	compatProcessWarning: compatProcessWarning,
	compatSetMethod: compatSetMethod,
	compatStaged: compatStaged,
	compatTemperature: compatTemperature,
	compatTitle: compatTitle,
	compatUsage: compatUsage,
	compute: compute,
	contextAction: contextAction,
	contextFailed: contextFailed,
	controller: controller,
	copied: copied,
	copyDetails: copyDetails,
	copyFailed: copyFailed,
	couchApply: couchApply,
	couchMemoryTitle: couchMemoryTitle,
	couchRestore: couchRestore,
	cpuApplyAuto: cpuApplyAuto,
	cpuApplyManual: cpuApplyManual,
	cpuApplying: cpuApplying,
	cpuCause: cpuCause,
	cpuCoreLabel: cpuCoreLabel,
	cpuCoreLocked: cpuCoreLocked,
	cpuCoresSummary: cpuCoresSummary,
	cpuDetectHelp: cpuDetectHelp,
	cpuDetected: cpuDetected,
	cpuEstimatedVid: cpuEstimatedVid,
	cpuFrequency: cpuFrequency,
	cpuGuidance: cpuGuidance,
	cpuHelperUnavailable: cpuHelperUnavailable,
	cpuLiveClock: cpuLiveClock,
	cpuManual: cpuManual,
	cpuManualHelp: cpuManualHelp,
	cpuModeBoot: cpuModeBoot,
	cpuMonitorApplying: cpuMonitorApplying,
	cpuNeedsDetection: cpuNeedsDetection,
	cpuNow: cpuNow,
	cpuOcTitle: cpuOcTitle,
	cpuOnBoot: cpuOnBoot,
	cpuOperationFailed: cpuOperationFailed,
	cpuPleaseWait: cpuPleaseWait,
	cpuPresetBoardAverage: cpuPresetBoardAverage,
	cpuPresetMidPoint: cpuPresetMidPoint,
	cpuPresetSafeMaximum: cpuPresetSafeMaximum,
	cpuScale: cpuScale,
	cpuServiceAction: cpuServiceAction,
	cpuServiceFailed: cpuServiceFailed,
	cpuStatusUnavailable: cpuStatusUnavailable,
	cpuTarget: cpuTarget,
	cpuTemperature: cpuTemperature,
	cpuThermalLimit: cpuThermalLimit,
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
	cuKernelAction: cuKernelAction,
	cuKernelFailed: cuKernelFailed,
	cuKernelManaged: cuKernelManaged,
	cuOperationFailed: cuOperationFailed,
	current: current,
	desktopCode: desktopCode,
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
	exitStatus: exitStatus,
	external: external,
	fan: fan,
	fanBalanced: fanBalanced,
	fanBoost: fanBoost,
	fanCause: fanCause,
	fanCurvePoints: fanCurvePoints,
	fanDeckyOverride: fanDeckyOverride,
	fanDesktopControl: fanDesktopControl,
	fanDesktopOverride: fanDesktopOverride,
	fanDesktopPresets: fanDesktopPresets,
	fanExternalAction: fanExternalAction,
	fanExternalFailed: fanExternalFailed,
	fanGuidance: fanGuidance,
	fanHottest: fanHottest,
	fanLivePresets: fanLivePresets,
	fanManualControl: fanManualControl,
	fanManualShort: fanManualShort,
	fanModeCurve: fanModeCurve,
	fanModeFirmware: fanModeFirmware,
	fanModeFixed: fanModeFixed,
	fanModeMix: fanModeMix,
	fanOperationFailed: fanOperationFailed,
	fanOverview: fanOverview,
	fanPresets: fanPresets,
	fanPresetsHint: fanPresetsHint,
	fanPump: fanPump,
	fanPumpFloor: fanPumpFloor,
	fanPwmChannel: fanPwmChannel,
	fanQuiet: fanQuiet,
	fanResume: fanResume,
	fanRpmObserved: fanRpmObserved,
	fanServiceDrives: fanServiceDrives,
	fanSharedFloor: fanSharedFloor,
	fanStopped: fanStopped,
	fanUnverified: fanUnverified,
	fanWiring: fanWiring,
	fans: fans,
	gameCommunity: gameCommunity,
	gameCpuNote: gameCpuNote,
	gameCurrent: gameCurrent,
	gameNoProfile: gameNoProfile,
	gameNotRunning: gameNotRunning,
	gameProfileActive: gameProfileActive,
	gameProfileApplied: gameProfileApplied,
	gameProfileNotApplied: gameProfileNotApplied,
	gameProfileRestored: gameProfileRestored,
	gameProfileSave: gameProfileSave,
	gameProfilesAction: gameProfilesAction,
	gameProfilesFailed: gameProfilesFailed,
	gameSavedShort: gameSavedShort,
	gamesEmpty: gamesEmpty,
	gddr6Action: gddr6Action,
	gddr6Failed: gddr6Failed,
	gddr6LiveButton: gddr6LiveButton,
	gddr6LiveLeft: gddr6LiveLeft,
	gddr6Monitoring: gddr6Monitoring,
	gddr6MonitoringHint: gddr6MonitoringHint,
	gddr6Off: gddr6Off,
	gddr6PatchButton: gddr6PatchButton,
	gddr6PatchConfirm: gddr6PatchConfirm,
	gddr6PatchInactive: gddr6PatchInactive,
	gddr6PatchOk: gddr6PatchOk,
	gddr6PatchTitle: gddr6PatchTitle,
	gddr6Patching: gddr6Patching,
	gddr6Unavailable: gddr6Unavailable,
	governor: governor,
	governorConflict: governorConflict,
	governorMissing: governorMissing,
	governorService: governorService,
	governorStopped: governorStopped,
	governorUnresponsive: governorUnresponsive,
	gpuAction: gpuAction,
	gpuActiveRange: gpuActiveRange,
	gpuBusyCause: gpuBusyCause,
	gpuBusyFailed: gpuBusyFailed,
	gpuBusyGuidance: gpuBusyGuidance,
	gpuCause: gpuCause,
	gpuConflictFailed: gpuConflictFailed,
	gpuDbusAction: gpuDbusAction,
	gpuDbusCause: gpuDbusCause,
	gpuDbusFailed: gpuDbusFailed,
	gpuDetails: gpuDetails,
	gpuFabricClock: gpuFabricClock,
	gpuLive: gpuLive,
	gpuMemoryClock: gpuMemoryClock,
	gpuOperationFailed: gpuOperationFailed,
	gpuRangeAction: gpuRangeAction,
	gpuRangeCause: gpuRangeCause,
	gpuRangeFailed: gpuRangeFailed,
	gpuResets: gpuResets,
	gpuResetsHint: gpuResetsHint,
	gpuResetsNone: gpuResetsNone,
	gpuServiceAction: gpuServiceAction,
	gpuServiceFailed: gpuServiceFailed,
	gpuSocClock: gpuSocClock,
	gpuValidatedRange: gpuValidatedRange,
	gpuVerifyFailed: gpuVerifyFailed,
	gpuVoltage: gpuVoltage,
	gpuVoltageFailed: gpuVoltageFailed,
	hardwareAction: hardwareAction,
	hardwareFailed: hardwareFailed,
	helperAction: helperAction,
	helperCause: helperCause,
	helperFailed: helperFailed,
	hide: hide,
	highFrequencyCyanOnly: highFrequencyCyanOnly,
	highFrequencyPoints: highFrequencyPoints,
	highFrequencyPointsHint: highFrequencyPointsHint,
	inputVoltage: inputVoltage,
	install: install,
	installExactProfile: installExactProfile,
	internalAction: internalAction,
	internalFailed: internalFailed,
	keep: keep,
	language: language,
	launchCoach: launchCoach,
	launchCoachHint: launchCoachHint,
	launchCoachNeedsProton: launchCoachNeedsProton,
	launchCoachNext: launchCoachNext,
	layoutGrid: layoutGrid,
	layoutList: layoutList,
	likelyCause: likelyCause,
	liveRoutingUnchanged: liveRoutingUnchanged,
	loadingCpu: loadingCpu,
	loadingGpu: loadingGpu,
	loadingTopology: loadingTopology,
	manualApplyWarning: manualApplyWarning,
	memory: memory,
	memoryAllocation: memoryAllocation,
	memoryAndVideo: memoryAndVideo,
	memoryBackingSwap: memoryBackingSwap,
	memoryFree: memoryFree,
	memoryMonitoring: memoryMonitoring,
	memoryVideo: memoryVideo,
	mode: mode,
	monitoring: monitoring,
	more: more,
	next: next,
	no: no,
	noResponseAction: noResponseAction,
	noResponseFailed: noResponseFailed,
	oberonBusy: oberonBusy,
	oberonIdle: oberonIdle,
	oberonReady: oberonReady,
	operationInProgress: operationInProgress,
	panelAppearance: panelAppearance,
	panelBack: panelBack,
	panelDefaultMonitor: panelDefaultMonitor,
	panelEntryView: panelEntryView,
	panelHome: panelHome,
	panelLastView: panelLastView,
	panelMemoryTimeout: panelMemoryTimeout,
	panelMinutesLeft: panelMinutesLeft,
	panelQuick: panelQuick,
	panelResetAppearance: panelResetAppearance,
	panelSelected: panelSelected,
	panelSensorGroup: panelSensorGroup,
	pending: pending,
	perGameProfiles: perGameProfiles,
	persistent: persistent,
	personalization: personalization,
	power: power,
	privilegeAction: privilegeAction,
	privilegeFailed: privilegeFailed,
	profileBalanced: profileBalanced,
	profileBenchmark: profileBenchmark,
	profileGaming: profileGaming,
	profileRecovery: profileRecovery,
	protocolAction: protocolAction,
	protocolCause: protocolCause,
	protocolFailed: protocolFailed,
	pythonAction: pythonAction,
	ramTotal: ramTotal,
	ramUsed: ramUsed,
	readOnly: readOnly,
	refreshInterval: refreshInterval,
	refreshIntervalHint: refreshIntervalHint,
	remove: remove,
	removeGame: removeGame,
	reportRecorded: reportRecorded,
	reportTarget: reportTarget,
	reportsClear: reportsClear,
	reportsEmpty: reportsEmpty,
	reportsSend: reportsSend,
	reportsSendAll: reportsSendAll,
	reportsSent: reportsSent,
	reportsTab: reportsTab,
	requestAction: requestAction,
	requestFailed: requestFailed,
	restartService: restartService,
	restore: restore,
	retryGuidance: retryGuidance,
	runAutomaticFirst: runAutomaticFirst,
	safeCuMinimum: safeCuMinimum,
	safeRange: safeRange,
	save: save,
	savedGames: savedGames,
	sensorInventory: sensorInventory,
	sensorLayout: sensorLayout,
	sensorReading: sensorReading,
	serviceNotInstalled: serviceNotInstalled,
	serviceRemovedBootProfile: serviceRemovedBootProfile,
	serviceRunningBoot: serviceRunningBoot,
	serviceRunningNoBoot: serviceRunningNoBoot,
	serviceStarting: serviceStarting,
	serviceStopped: serviceStopped,
	serviceStoppedBoot: serviceStoppedBoot,
	settingsTab: settingsTab,
	sleepActions: sleepActions,
	sleepDescPause: sleepDescPause,
	sleepDescS3: sleepDescS3,
	sleepDescS4: sleepDescS4,
	sleepDiskDesc: sleepDiskDesc,
	sleepDiskPlatform: sleepDiskPlatform,
	sleepDiskShutdown: sleepDiskShutdown,
	sleepDiskStorage: sleepDiskStorage,
	sleepEightCores: sleepEightCores,
	sleepHibernateDisk: sleepHibernateDisk,
	sleepHibernateNow: sleepHibernateNow,
	sleepHibernateStatus: sleepHibernateStatus,
	sleepInstallHint: sleepInstallHint,
	sleepInstant: sleepInstant,
	sleepLoading: sleepLoading,
	sleepMode: sleepMode,
	sleepModePause: sleepModePause,
	sleepModeS3: sleepModeS3,
	sleepModeS4: sleepModeS4,
	sleepModule: sleepModule,
	sleepNotInstalled: sleepNotInstalled,
	sleepNow: sleepNow,
	sleepOff: sleepOff,
	sleepPauseNow: sleepPauseNow,
	sleepPowerOff: sleepPowerOff,
	sleepReady: sleepReady,
	sleepRefresh: sleepRefresh,
	sleepResumeNow: sleepResumeNow,
	sleepShutdownDefault: sleepShutdownDefault,
	sleepShutdownDefaultDesc: sleepShutdownDefaultDesc,
	sleepShutdownWake: sleepShutdownWake,
	sleepShutdownWakeDesc: sleepShutdownWakeDesc,
	sleepStatus: sleepStatus,
	sleepTab: sleepTab,
	sleepThreads: sleepThreads,
	sleepTitle: sleepTitle,
	sleepUnlockedWarn: sleepUnlockedWarn,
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
	ttmAction: ttmAction,
	ttmApply: ttmApply,
	ttmApplyDescription: ttmApplyDescription,
	ttmCause: ttmCause,
	ttmFailed: ttmFailed,
	ttmGttOverride: ttmGttOverride,
	ttmHelp: ttmHelp,
	ttmKernelDefault: ttmKernelDefault,
	ttmLegacy: ttmLegacy,
	ttmLimit: ttmLimit,
	ttmNextBoot: ttmNextBoot,
	ttmNow: ttmNow,
	ttmReading: ttmReading,
	ttmSetElsewhere: ttmSetElsewhere,
	ttmSetElsewhereShort: ttmSetElsewhereShort,
	ttmTitle: ttmTitle,
	ttmUnavailable: ttmUnavailable,
	ttmVramPending: ttmVramPending,
	unavailable: unavailable,
	unchanged: unchanged,
	unknownCause: unknownCause,
	unlockFrequencies: unlockFrequencies,
	usage: usage,
	voltageApplyPoints: voltageApplyPoints,
	voltageConfirm: voltageConfirm,
	voltageCustom: voltageCustom,
	voltageDiscard: voltageDiscard,
	voltageGovernor: voltageGovernor,
	voltageHint: voltageHint,
	voltageLab: voltageLab,
	voltageNeedsCyan: voltageNeedsCyan,
	vramAction: vramAction,
	vramApply: vramApply,
	vramApplyDescription: vramApplyDescription,
	vramCurrentSize: vramCurrentSize,
	vramFailed: vramFailed,
	vramPartition: vramPartition,
	vramPending: vramPending,
	vramRebootRequired: vramRebootRequired,
	vramTtmConflict: vramTtmConflict,
	vramUnavailable: vramUnavailable,
	vrmUnavailable: vrmUnavailable,
	waitingForSample: waitingForSample,
	yes: yes
};

const catalogs = {
    en, es, "es-419": es419, pt, ru, pl, de, uk,
};
function normalizeQuickAccessLanguage(value) {
    const raw = String(value ?? "").trim().toLowerCase().replaceAll("_", "-").split(".", 1)[0];
    const aliases = {
        english: "en", spanish: "es", latam: "es-419", "spanish-latam": "es-419",
        portuguese: "pt", brazilian: "pt", "brazilian-portuguese": "pt",
        russian: "ru", polish: "pl", german: "de", ukrainian: "uk",
    };
    const exact = aliases[raw] ?? raw;
    const supported = new Set(["en", "es", "es-419", "pt", "ru", "pl", "de", "uk"]);
    if (supported.has(exact))
        return exact;
    // Steam can report a country locale instead of its "latam" language name.
    const latinSpanish = new Set(["419", "ar", "bo", "cl", "co", "cr", "cu", "do", "ec", "gt", "hn",
        "mx", "ni", "pa", "pe", "pr", "py", "sv", "us", "uy", "ve"]);
    const parts = exact.split("-");
    if (parts[0] === "es" && parts.slice(1).some((part) => latinSpanish.has(part)))
        return "es-419";
    const base = String(exact).split("-", 1)[0];
    return base === "es" || base === "pt" || base === "ru" || base === "pl" || base === "de" || base === "uk" ? base : "en";
}
function detectedLanguage() {
    const steam = globalThis;
    const localeList = steam.LocalizationManager?.m_rgLocalesToUse;
    if (Array.isArray(localeList)) {
        const first = localeList.find((value) => typeof value === "string" && value.trim());
        if (first)
            return first;
    }
    const steamLanguage = steam.SteamClient?.Settings?.GetCurrentLanguage?.();
    if (typeof steamLanguage === "string")
        return steamLanguage;
    return globalThis.navigator?.language ?? "en";
}
const LANGUAGE_STORAGE_KEY = "bc250-quick-access:language";
function storedLanguageSetting() {
    try {
        const raw = globalThis.localStorage?.getItem(LANGUAGE_STORAGE_KEY) ?? "auto";
        return raw === "auto" || Object.prototype.hasOwnProperty.call(catalogs, raw) ? raw : "auto";
    }
    catch {
        return "auto";
    }
}
let quickAccessLanguageSetting = storedLanguageSetting();
let quickAccessLanguage = quickAccessLanguageSetting === "auto"
    ? normalizeQuickAccessLanguage(detectedLanguage()) : quickAccessLanguageSetting;
// One object the whole panel reads at render time: switching languages
// rewrites it in place, so already-imported references follow.
const text = Object.assign({}, catalogs.en, catalogs[quickAccessLanguage]);
const languageListeners = new Set();
function applyQuickAccessLanguage(locale) {
    if (locale === quickAccessLanguage)
        return;
    quickAccessLanguage = locale;
    Object.assign(text, catalogs.en, catalogs[locale]);
    languageListeners.forEach((listener) => listener(locale));
}
function subscribeQuickAccessLanguage(listener) {
    languageListeners.add(listener);
    return () => { languageListeners.delete(listener); };
}
function getQuickAccessLanguageSetting() { return quickAccessLanguageSetting; }
function setQuickAccessLanguageSetting(setting) {
    quickAccessLanguageSetting = setting;
    try {
        globalThis.localStorage?.setItem(LANGUAGE_STORAGE_KEY, setting);
    }
    catch { /* best-effort only */ }
    applyQuickAccessLanguage(setting === "auto" ? normalizeQuickAccessLanguage(detectedLanguage()) : setting);
}
// Game Mode answers GetCurrentLanguage with a Promise: follow it once it settles.
try {
    const pending = globalThis.SteamClient?.Settings?.GetCurrentLanguage?.();
    if (pending && typeof pending.then === "function") {
        pending.then((value) => {
            if (quickAccessLanguageSetting === "auto" && typeof value === "string" && value.trim()) {
                applyQuickAccessLanguage(normalizeQuickAccessLanguage(value));
            }
        }, () => undefined);
    }
}
catch { /* Steam API unavailable */ }

const readBootParameters = callable("boot_parameters");
const writeBootParameter = callable("set_boot_parameter");
const switches = [
    { argument: "mitigations=off", label: "bootDisableMitigations", warning: "bootMitigationsWarning" },
    { argument: "nosmt", label: "bootDisableSmt" },
    { argument: "loglevel=0", label: "bootMuteMessages" },
    { argument: "amdgpu.sched_policy=2", label: "bootNonHws" },
    { argument: "nvme.poll_queues=1", label: "bootNvmePollQueues" },
    { argument: "sysctl.kernel.kexec_load_disabled=1", label: "bootKexec", warning: "bootKexecWarning" },
    { argument: "iommu.passthrough=0", label: "bootIommu", warning: "bootIommuWarning" },
    { argument: "intel_iommu=on", label: "bootIntelIommu", warning: "bootIntelIommuWarning" },
    { argument: "lockdown=integrity", label: "bootLockdown", warning: "bootLockdownWarning" },
    { argument: "lsm=landlock,lockdown,yama,integrity,apparmor,bpf", label: "bootLsm", warning: "bootLsmWarning" },
    { argument: "modules-load=bc250_memory", label: "bootGddr6", warning: "bootGddr6Warning" },
    { argument: "modprobe.blacklist=bc250_memory", label: "bootSmuGuard" },
    { argument: "amdgpu.bc250_cc_write_mode=3", label: "bootUnlockCu", mastag: true, warning: "bootCuWarning" },
    { argument: "amdgpu.bc250_dynamic_uma=1", label: "bootDynamicUma", mastag: true },
    { argument: "amdgpu.cyan_skillfish_dynamic_uma=0", label: "bootDynamicUmaOptout" },
    { argument: "amdgpu.bc250_hdmi21=0", label: "bootDisableHdmi21", mastag: true },
    { argument: "amdgpu.cs_relink_ms=0", label: "bootDisableRelink", mastag: true },
    { argument: "amdgpu.bc250_ch7218_quirk=1", label: "bootCh7218Fix", mastag: true },
    { argument: "amdgpu.bc250_ch7218_vrr=1", label: "bootCh7218Vrr", mastag: true },
    { argument: "amdgpu.bc250_pcon_force_dsc=1", label: "bootForceDsc", mastag: true },
    { argument: "amdgpu.cs_relink_at_boot=1", label: "bootRelink", mastag: true },
];
const valueOptions = [
    { argument: "amdgpu.bc250_cc_wgp_mask", label: "bootWgpMask", format: "bootWgpFormat",
        pattern: /^0x[01]?[0-9a-f](?:,0x[01]?[0-9a-f]){3}$/i },
    { argument: "amdgpu.bc250_hdr10plus_vsif", label: "bootHdr10", format: "bootHdrFormat",
        pattern: /^8b8490[0-9a-f]{48}$/i },
];
const bootLoaderNames = {
    "rpm-ostree": "rpm-ostree",
    grub: "GRUB", "steamos-grub": "GRUB (SteamOS)", grubby: "GRUB / grubby",
    limine: "Limine", "limine-conf": "Limine", refind: "rEFInd",
};
function parameterStatus(item, configured) {
    if (item.external && !item.managed)
        return text.bootExternal;
    return item.configured === item.active ? configured : text.bootPendingRestart;
}
function BootParameters({ busy }) {
    const [boot, setBoot] = SP_REACT.useState(null);
    const [error, setError] = SP_REACT.useState("");
    const [loading, setLoading] = SP_REACT.useState(false);
    const [editor, setEditor] = SP_REACT.useState(null);
    const [returnFocus, setReturnFocus] = SP_REACT.useState(null);
    const [draft, setDraft] = SP_REACT.useState("");
    const pending = SP_REACT.useRef(false);
    const mounted = SP_REACT.useRef(true);
    SP_REACT.useEffect(() => {
        mounted.current = true;
        return () => { mounted.current = false; };
    }, []);
    const request = SP_REACT.useCallback(async (operation) => {
        if (pending.current)
            return;
        pending.current = true;
        setLoading(true);
        setError("");
        try {
            const result = await operation();
            if (!mounted.current)
                return;
            if (result.ok && result.boot)
                setBoot(result.boot);
            else
                setError((result.error || text.error).replace(/^QUICK_ACCESS_BOOT:\s*/, ""));
        }
        catch (reason) {
            if (!mounted.current)
                return;
            setError(reason instanceof Error ? reason.message : text.error);
        }
        finally {
            pending.current = false;
            if (mounted.current)
                setLoading(false);
        }
    }, []);
    SP_REACT.useEffect(() => {
        if (!busy)
            void request(readBootParameters);
    }, [busy, request]);
    const blocked = busy || loading || (Boolean(error) && !boot);
    const confirm = (kind, argument, value, label, warning) => {
        const desc = kind === "smt-live" ? text.bootSmtLiveNote : [warning, text.bootAfterRestart].filter(Boolean).join(" ");
        const okLabel = kind === "smt-live" ? text.apply : (value === "" || value === "off" ? text.bootRestoreDefault : text.apply);
        DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: label, strDescription: desc, strOKButtonText: okLabel, bDestructiveWarning: Boolean(warning), onOK: () => {
                setEditor(null);
                void request(() => writeBootParameter(kind, argument, value));
            } }));
    };
    const switchRows = (mastag) => boot && boot.available ? switches.flatMap((spec) => {
        if (Boolean(spec.mastag) !== mastag)
            return [];
        if (spec.label === "bootLsm" && boot.distro !== "ubuntu" && !boot.arguments[spec.argument]?.managed)
            return [];
        if (spec.argument === "modules-load=bc250_memory" && boot.arguments["modprobe.blacklist=bc250_memory"]?.configured)
            return [];
        const item = boot.arguments[spec.argument];
        if (!item || !boot.allowed.includes(spec.argument))
            return [];
        const supported = boot.parameters[spec.argument]?.supported ?? true;
        if (!supported && !item.managed && !item.configured && !item.active)
            return [];
        const enable = !item.managed;
        return [SP_JSX.jsx(SwitchRow, { label: text[spec.label], checked: item.configured, description: !supported && item.managed ? text.bootIsUnsupported : item.external || item.configured !== item.active ? parameterStatus(item, item.configured ? text.enabled : text.disabled) : undefined, danger: item.configured !== item.active, disabled: blocked || (item.external && !item.managed) || (!supported && enable), onChange: () => confirm("switch", spec.argument, enable ? "on" : "off", text[spec.label], enable && spec.warning ? text[spec.warning] : undefined) }, spec.argument)];
    }) : [];
    const mastagRows = switchRows(true);
    const advancedRows = boot?.available && boot.backend !== "steamos-grub" ? valueOptions.flatMap((spec) => {
        const item = boot.values[spec.argument];
        if (!item || (!item.supported && !item.managed && item.configured === item.active))
            return [];
        const value = draft.trim();
        const valid = spec.pattern.test(value) && (spec.argument !== "amdgpu.bc250_cc_wgp_mask" || value.split(",").some((part) => parseInt(part, 16) !== 0));
        const open = editor === spec.argument;
        const canEdit = item.supported && !item.external;
        return [SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: open ? (event) => {
                    event.preventDefault();
                    event.stopPropagation();
                    setEditor(null);
                    setReturnFocus(spec.argument);
                } : undefined, children: [SP_JSX.jsx(ListButton, { label: text[spec.label], expanded: open, focusOnMount: !open && returnFocus === spec.argument, detail: !item.supported && item.managed ? text.bootIsUnsupported : undefined, value: parameterStatus(item, item.configured ? text.enabled : text.disabled), warning: item.configured !== item.active, disabled: blocked || (!canEdit && !item.managed), onActivate: () => {
                            setReturnFocus(null);
                            setDraft(item.configured ?? "");
                            setEditor(open ? null : spec.argument);
                        } }), open ? SP_JSX.jsxs("div", { className: "bc250-drawer", children: [canEdit ? SP_JSX.jsx(DFL.TextField, { label: text[spec.label], description: text[spec.format], value: draft, disabled: blocked, focusOnMount: true, onChange: (event) => setDraft(event.target.value) }) : null, canEdit && draft && !valid ? SP_JSX.jsx("p", { className: "bc250-note", children: text.bootInvalidValue }) : null, SP_JSX.jsxs(ActionRow, { children: [canEdit ? SP_JSX.jsx(Action, { label: text.apply, disabled: blocked || !valid || value === item.configured, onActivate: () => confirm("value", spec.argument, value, text[spec.label]) }) : null, item.managed ? SP_JSX.jsx(Action, { label: text.bootRestoreDefault, disabled: blocked, onActivate: () => confirm("value", spec.argument, "", text[spec.label]) }) : null] })] }) : null] }, spec.argument)];
    }) : [];
    return SP_JSX.jsxs("section", { className: "bc250-compact-section", children: [SP_JSX.jsx("div", { className: "bc250-heading", children: SP_JSX.jsx("h2", { children: text.bootParameters }) }), boot?.distro ? SP_JSX.jsx(Reading, { label: text.bootDistro, value: boot.distro }) : null, boot ? SP_JSX.jsx(Reading, { label: text.bootLoader, value: bootLoaderNames[boot.backend] ?? text.unavailable }) : null, loading ? SP_JSX.jsx("p", { className: "bc250-note", role: "status", children: text.bootLoading }) : null, error ? SP_JSX.jsx("p", { className: "bc250-note bc250-game-details", role: "alert", children: error }) : null, boot && !boot.available ? SP_JSX.jsx("p", { className: "bc250-note", children: text.bootUnsupported }) : null, switchRows(false), boot?.available && boot.smt?.supported ? SP_JSX.jsx(SwitchRow, { label: text.bootSmtLive, checked: boot.smt.control === "on", description: text.bootSmtLiveNote, disabled: blocked, onChange: () => confirm("smt-live", "smt", boot.smt?.control === "on" ? "off" : "on", text.bootSmtLive) }, "smt-live") : null, mastagRows.length || advancedRows.length ? SP_JSX.jsxs("section", { className: "bc250-settings-section", children: [SP_JSX.jsx("h3", { children: text.bootMastag }), mastagRows, advancedRows] }) : null, SP_JSX.jsx(Action, { label: text.bootRecheck, disabled: busy || loading, onActivate: () => void request(readBootParameters) })] });
}

const fields = ["launch_options", "compat_tool"];
const missingAPI = "Steam could not report or verify the current game settings. Open Desktop Mode to manage this preset.";
const steamAPI = () => globalThis.SteamClient;
async function activeAccount() {
    const id = await steamAPI()?.WebChat?.GetCurrentUserAccountID?.();
    if (!Number.isInteger(id) || id <= 0 || id > 0xFFFFFFFF)
        throw new Error(missingAPI);
    return String(id);
}
function mastagGraphicsOption(options, field, value) {
    const key = field === "scaler" ? "PROTON_USE_OPTISCALER" : "BC250_OPTISCALER_EXTRA";
    const allowed = field === "scaler"
        ? ["0", "freefg-all", "freefg-hlxfsr4", "freefg-hlxfsr4full", "freefg", "freefg-hlxdlss", "freefg-hlxdlssk"]
        : ["FrameGen.Enabled=true", "FrameGen.Enabled=false"];
    const token = field === "frame_generation" && value !== "automatic" ? "FrameGen.Enabled=" + value : value;
    if (token !== "automatic" && !allowed.includes(token))
        throw new Error("Unsupported MastaG graphics setting.");
    if (field === "frame_generation" && value === "true" && /(?:^|\s)PROTON_USE_OPTISCALER=0(?=\s|$)/.test(options)) {
        throw new Error("FreeFG requires OptiScaler.");
    }
    const offset = options.indexOf("%command%");
    const head = offset < 0 ? options : options.slice(0, offset);
    const pattern = new RegExp("(?<!\\S)" + key + "=([^\\s]+)(?=\\s|$)", "g");
    const matches = [...head.matchAll(pattern)];
    if (matches.length > 1 || matches.some((match) => !allowed.includes(match[1])) ||
        (!matches.length && new RegExp("\\b" + key + "\\s*=").test(head))) {
        throw new Error("Edit the existing OptiScaler launch override in Steam first.");
    }
    if (token === "automatic" && !matches.length)
        return options;
    const stripped = head.replace(pattern, "").trim();
    const rest = offset < 0 ? ["%command%", stripped].filter(Boolean).join(" ")
        : [stripped, options.slice(offset)].filter(Boolean).join(" ");
    const prefix = /^BC250_GAME_PRESET=(?:matching|everything|0)\s+/.exec(rest)?.[0] ?? "";
    if (token === "automatic")
        return rest;
    return prefix + key + "=" + token + " " + rest.slice(prefix.length);
}
async function readSteam(appId, wanted) {
    if (!Object.keys(wanted).length)
        return {};
    const apps = steamAPI()?.Apps;
    if (!apps?.RegisterForAppDetails)
        throw new Error(missingAPI);
    const details = await new Promise((resolve, reject) => {
        let handle;
        const timer = setTimeout(() => {
            handle?.unregister();
            reject(new Error(missingAPI));
        }, 2500);
        try {
            handle = apps.RegisterForAppDetails(Number(appId), (value) => {
                clearTimeout(timer);
                queueMicrotask(() => handle?.unregister());
                resolve(value);
            });
        }
        catch (error) {
            clearTimeout(timer);
            reject(error);
        }
    });
    const values = {};
    if (wanted.launch_options !== undefined) {
        if (typeof details.strLaunchOptions !== "string")
            throw new Error(missingAPI);
        values.launch_options = details.strLaunchOptions;
    }
    if (wanted.compat_tool !== undefined) {
        if (typeof details.strCompatToolName !== "string" || !Number.isInteger(details.nCompatToolPriority)) {
            throw new Error(missingAPI);
        }
        values.compat_tool = details.nCompatToolPriority >= 250 ? details.strCompatToolName : "";
    }
    return values;
}
async function writeSteam(appId, account, values, expected) {
    for (const key of fields) {
        const target = values[key];
        if (target === undefined)
            continue;
        if (await activeAccount() !== account)
            throw new Error("The active Steam account changed.");
        const actual = (await readSteam(appId, { [key]: target }))[key];
        if (actual === target)
            continue;
        if (actual !== expected[key])
            throw new Error("The game settings changed in Steam.");
        const apps = steamAPI()?.Apps;
        const setter = key === "launch_options" ? apps?.SetAppLaunchOptions : apps?.SpecifyCompatTool;
        if (!setter)
            throw new Error(missingAPI);
        if (await activeAccount() !== account)
            throw new Error("The active Steam account changed.");
        await setter.call(apps, Number(appId), target);
        let verified = false;
        for (let attempt = 0; attempt < 8 && !verified; attempt++) {
            if (await activeAccount() !== account)
                throw new Error("The active Steam account changed.");
            verified = (await readSteam(appId, { [key]: target }))[key] === target;
            if (!verified)
                await new Promise((resolve) => setTimeout(resolve, 125));
        }
        if (!verified)
            throw new Error(missingAPI);
    }
}
async function step(rpc, appId, account, action, data = {}) {
    const result = await rpc(appId, account, action, data);
    if (result.ok !== true)
        throw new Error(result.error || "Could not save the game preset.");
    return result;
}
async function presetStatus(rpc, appId) {
    return step(rpc, appId, await activeAccount(), "status");
}
async function selectedSteamProton(appId, account) {
    if (await activeAccount() !== account)
        throw new Error("The active Steam account changed.");
    return (await readSteam(appId, { compat_tool: "" })).compat_tool ?? "";
}
const writingPresets = new Set();
async function changeSteamPreset(rpc, appId, build, wanted, choice = {}, restore = false, expectedAccount) {
    const account = await activeAccount();
    if (expectedAccount !== undefined && account !== expectedAccount)
        throw new Error("The active Steam account changed.");
    const key = `${account}:${appId}`;
    if (writingPresets.has(key))
        throw new Error("Another change to this game's settings is still running.");
    writingPresets.add(key);
    try {
        await updateSteamPreset(rpc, appId, account, build, wanted, choice, restore);
    }
    finally {
        writingPresets.delete(key);
    }
}
async function updateSteamPreset(rpc, appId, account, build, wanted, choice, restore) {
    const status = await step(rpc, appId, account, "status");
    if (status.pending) {
        await writeSteam(appId, account, status.pending.before, status.pending.after);
        await step(rpc, appId, account, "abort", { id: status.pending.id });
        if (restore && !status.current?.backup && !status.current?.radv)
            return;
    }
    const fieldsToRead = restore
        ? Object.fromEntries(Object.keys(status.current?.backup ?? {}).map((key) => [key, ""]))
        : wanted;
    const before = await readSteam(appId, fieldsToRead);
    const after = restore ? {} : build(before);
    const started = await step(rpc, appId, account, "begin", { before, after, choice, restore });
    const operation = started.pending;
    if (!operation)
        throw new Error("Steam preset backup could not be verified.");
    try {
        await writeSteam(appId, account, operation.after, operation.before);
        if (await activeAccount() !== account)
            throw new Error("The active Steam account changed.");
        await step(rpc, appId, account, "commit", { id: operation.id });
    }
    catch (error) {
        // A lost RPC reply may mean that the commit succeeded. Recover only when
        // the backend still owns this exact transaction.
        const status = await step(rpc, appId, account, "status");
        if (status.pending?.id !== operation.id)
            throw error;
        await writeSteam(appId, account, operation.before, operation.after);
        await step(rpc, appId, account, "abort", { id: operation.id });
        throw error;
    }
}

var codes = [
	{
		code: "BC250-EAC-001",
		markers: [
			"Bazzite requires Secure Boot before enabling EAC boot arguments",
			"Easy Anti-Cheat Linux v2 requires TPM 2.0, IOMMU and Secure Boot",
			"Can't set EAC's kernel arguments. Secure Boot is off"
		],
		exit_statuses: [
		],
		retryable: false
	},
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
		code: "BC250-COUCH-001",
		markers: [
			"couch250: conflicting configuration found"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-TTM-002",
		markers: [
			"of system memory the next boot will have"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-VRAM-002",
		markers: [
			"bc250_memory: SMU debug access is locked",
			"bc250_memory bc250_memory: SMU debug access is locked"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-OSTREE-002",
		markers: [
			"rpm-ostree cannot verify the signature"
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
		code: "BC250-VRM-001",
		markers: [
			"Remove the external telemetry service before installing the driver",
			"Cannot verify apu-telemetry.service"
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
		code: "BC250-KERNEL-003",
		markers: [
			"BC250_SENSOR_LOCKDOWN_INTEGRITY"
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
		code: "BC250-CONFIG-002",
		markers: [
			"supposedly safe voltage",
			"The active Cyan voltage curve decreases as frequency rises"
		],
		exit_statuses: [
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
		code: "BC250-OSTREE-001",
		markers: [
			"Cannot read rpm-ostree deployments",
			"Malformed overlay initrd filename",
			"error: Loading sysroot:",
			"rpm-ostree returned invalid deployment data"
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
		code: "BC250-CYAN-001",
		markers: [
			"blocks Cyan SMU access"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-AI-003",
		markers: [
			"BC250_TOOL_AI_DOWNLOAD"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-UMA-001",
		markers: [
			"BC250_TOOL_DYNAMIC_UMA"
		],
		exit_statuses: [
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
		code: "BC250-AI-006",
		markers: [
			"BC250_TOOL_AI_RUNTIME"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-MESH-001",
		markers: [
			"BC250_TOOL_DIRECTMESH"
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
		code: "BC250-AI-001",
		markers: [
			"BC250_TOOL_AI_VULKAN"
		],
		exit_statuses: [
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
			"rebuilt nct6687 has vermagic",
			"Kernel lockdown is active",
			"DKMS tree already contains"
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
		code: "BC250-FW-001",
		markers: [
			"BC250_IOMMU_FAILURE",
			"remove amdgpu from MODULES in mkinitcpio",
			"mkinitcpio.conf uses kms without modconf",
			"bc250-iommu-gpu-passthrough"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-AI-004",
		markers: [
			"BC250_TOOL_AI_BUILD"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-AI-005",
		markers: [
			"BC250_TOOL_AI_INPUT",
			"q36: required metadata key is missing: tokenizer.ggml.pre"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-BATOCERA-001",
		markers: [
			"BC250_TOOL_BATOCERA"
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
		code: "BC250-BOOT-001",
		markers: [
			"QUICK_ACCESS_BOOT"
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
		code: "BC250-FW-002",
		markers: [
			"BC250_SECUREBOOT_FAILURE",
			"System is not in Setup Mode",
			"sbctl enroll-keys",
			"limine-enroll-config"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-AI-002",
		markers: [
			"BC250_TOOL_AI_SMU"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-AI-007",
		markers: [
			"BC250_TOOL_AI_RUN"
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
			"gpu_busy_percent",
			"GPU load or live clock telemetry is unavailable"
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
			"Could not connect to server",
			"Failed to connect to copr.fedorainfracloud.org",
			"problems accessing Github Api",
			"Connection timed out",
			"Operation timed out",
			"Recv failure: Connection reset",
			"Send failure: Connection reset",
			"Usable URL not found",
			"Cannot prepare internal mirrorlist"
		],
		exit_statuses: [
		],
		retryable: false
	},
	{
		code: "BC250-SLEEP-001",
		markers: [
			"bc250-s3[.]cpio"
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
			"SMU_IN_USE",
			"SMU_BUSY",
			"Oberon profile changes require an idle GPU"
		],
		exit_statuses: [
			75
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
	"Remove the external telemetry service before installing the driver",
	"Easy Anti-Cheat Linux v2 requires TPM 2.0, IOMMU and Secure Boot",
	"Bazzite requires Secure Boot before enabling EAC boot arguments",
	"per-game install unexpectedly enabled the driver system-wide",
	"The active Cyan voltage curve decreases as frequency rises",
	"q36: required metadata key is missing: tokenizer.ggml.pre",
	"skipping ABI check (stock module or objdump unavailable)",
	"Error executing command as another user: Not authorized",
	"insufficient UIDs or GIDs available in user namespace",
	"bc250_memory bc250_memory: SMU debug access is locked",
	"Can't set EAC's kernel arguments. Secure Boot is off",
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
	"GPU load or live clock telemetry is unavailable",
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
	"rpm-ostree returned invalid deployment data",
	"Oberon profile changes require an idle GPU",
	"DKMS installation did not produce a module",
	"systemd-sysext or another immutable layer",
	"couch250: conflicting configuration found",
	"of system memory the next boot will have",
	"remove amdgpu from MODULES in mkinitcpio",
	"mkinitcpio.conf uses kms without modconf",
	"bc250_memory: SMU debug access is locked",
	"cannot execute: required file not found",
	"Another git process seems to be running",
	"fork: Resource temporarily unavailable",
	"package keyring could not be refreshed",
	"rpm-ostree cannot verify the signature",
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
	"Cannot verify apu-telemetry.service",
	"GDDR6 patch did not finish in time",
	"stress is required by bc250-detect",
	"pacman database is still read-only",
	"Cannot prepare internal mirrorlist",
	"Cannot read rpm-ostree deployments",
	"STEAMOS_BUILD_RUNTIME_INCOMPATIBLE",
	"shared contract could not be read",
	"match the active immutable kernel",
	"Malformed overlay initrd filename",
	"Cyan configuration is not usable",
	"disagrees with this system about",
	"shared contract is not installed",
	"sudo: timed out reading password",
	"Failed to build AIC8800 modules.",
	"was built for contract revision",
	"QUICK_ACCESS_CU_SERVICE_PROFILE",
	"kernel and headers do not match",
	"installed for the active kernel",
	"BC250_SENSOR_LOCKDOWN_INTEGRITY",
	"probe with driver amdgpu failed",
	"install the LAN firewall helper",
	"SteamOS reports a writable root",
	"computed checksum did NOT match",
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
	"problems accessing Github Api",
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
	"Could not connect to server",
	"bc250-iommu-gpu-passthrough",
	"System is not in Setup Mode",
	"STEAMOS_AMDGPU_BUILD_FAILED",
	"headers for another kernel",
	"DKMS tree already contains",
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
	"Kernel lockdown is active",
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
	"BC250_SECUREBOOT_FAILURE",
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
	"supposedly safe voltage",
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
	"error: Loading sysroot:",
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
	"blocks Cyan SMU access",
	"BC250_TOOL_AI_DOWNLOAD",
	"BC250_TOOL_DYNAMIC_UMA",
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
	"BC250_TOOL_AI_RUNTIME",
	"BC250_TOOL_DIRECTMESH",
	"QUICK_ACCESS_TIMEOUT",
	"patched_freq_metrics",
	"QUICK_ACCESS_CU_MODE",
	"nct6687 build failed",
	"QUICK_ACCESS_CONTEXT",
	"CU_BACKEND_UNTRUSTED",
	"Connection timed out",
	"Usable URL not found",
	"ninja: build stopped",
	"limine-enroll-config",
	"BC250_TOOL_AI_VULKAN",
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
	"BC250_IOMMU_FAILURE",
	"BC250_TOOL_AI_BUILD",
	"BC250_TOOL_AI_INPUT",
	"BC250_TOOL_BATOCERA",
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
	"QUICK_ACCESS_BOOT",
	"so pacman is busy",
	"Cyan D-Bus policy",
	"QUICK_ACCESS_AUTH",
	"CU_HELPER_MISSING",
	"FIRMA: INCORRECTO",
	"returned error: 5",
	"sbctl enroll-keys",
	"BC250_TOOL_AI_SMU",
	"BC250_TOOL_AI_RUN",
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
	"bc250-s3[.]cpio",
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
	"SMU_BUSY",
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

const getSensorInventory = callable("sensor_inventory");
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
const restartGpuGovernorService = callable("restart_gpu_governor_service");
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
const couchMemory = callable("couch_memory");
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
const getCommunityPresets = callable("game_community_presets");
const communityTransaction = callable("community_preset_transaction");
const MASTAG_PREFIX_RE = /^BC250_GAME_PRESET=(?:matching|everything|0)(?:\s+|$)/;
function composeDeckyLaunchOptions(existing, opts) {
    let body = existing.trim();
    const prevMatch = MASTAG_PREFIX_RE.exec(body);
    const prevModeToken = prevMatch ? prevMatch[0].trim().split("=")[1] : "";
    if (opts.communityLaunch !== undefined) {
        body = opts.communityLaunch.trim();
    }
    else {
        body = body.replace(MASTAG_PREFIX_RE, "").trim();
    }
    const mode = opts.mastagMode;
    const token = mode === undefined
        ? prevModeToken
        : mode === "automatic" ? "" : mode === "off" ? "0" : mode;
    body = body.replace(MASTAG_PREFIX_RE, "").trim();
    if (/\bBC250_GAME_PRESET\s*=/.test(body))
        throw new Error("Edit the existing BC250_GAME_PRESET in Steam first.");
    if (!token)
        return body;
    if (!body)
        return `BC250_GAME_PRESET=${token} %command%`;
    const cmd = body.includes("%command%") ? body : `%command% ${body}`;
    return `BC250_GAME_PRESET=${token} ${cmd}`;
}
const getDiagnostics = callable("diagnostics_list");
const clearDiagnostics = callable("diagnostics_clear");
const sendDiagnosticReport = callable("send_diagnostic_report");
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
function fanReadings(state) {
    return (state.fan_channel_options ?? []).map((option) => {
        const sample = state.fan_samples?.find(({ channel }) => channel === option.channel);
        if (!sample)
            return option;
        return {
            ...option,
            rpm: sample.rpm ?? option.rpm,
            rpm_observed: sample.rpm == null ? option.rpm_observed : sample.rpm > 0,
            percent: sample.duty == null ? option.percent : Math.round(sample.duty * 100 / 255),
            mode: sample.mode ?? option.mode,
        };
    });
}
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
async function restoreGameProfile(appId) {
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
async function onGameStop(appId) {
    if (runningGame?.appId === appId)
        setRunningGame(null);
    await restoreGameProfile(appId);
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
        if (first) {
            const name = appName(update.unAppID);
            void onGameStart(appId, name);
            void offerLaunchCoach(appId, name);
        }
        return;
    }
    instances.delete(update.nInstanceID);
    if (instances.size === 0) {
        runningInstances.delete(appId);
        void onGameStop(appId);
    }
}
const ACCENT_KEYS = ["blue", "orange", "cyan", "white", "purple", "green"];
const ACCENT_SWATCHES = {
    blue: { focus: tokens.colors.blue, focus_soft: tokens.colors.blue_soft, label: text.accentBlue },
    orange: { focus: tokens.colors.orange, focus_soft: tokens.colors.orange_soft, label: text.accentOrange },
    cyan: { focus: tokens.colors.cyan, focus_soft: tokens.colors.cyan_soft, label: text.accentCyan },
    white: { focus: "#b5c1d0", focus_soft: "#2a3541", label: text.accentWhite },
    purple: { focus: tokens.colors.purple, focus_soft: tokens.colors.purple_soft, label: text.accentPurple },
    green: { focus: tokens.colors.green, focus_soft: tokens.colors.green_soft, label: text.accentGreen },
};
const REFRESH_INTERVAL_OPTIONS = [500, 1000, 2000];
const GDDR6_TIMEOUT_OPTIONS = [2, 5, 10];
const ENTRY_VIEW_OPTIONS = [
    { key: "home", label: text.panelHome }, { key: "last", label: text.panelLastView }, { key: "monitor", label: text.monitoring },
];
const MONITOR_SECTIONS = [
    { key: "cpu", label: "CPU" }, { key: "gpu", label: "GPU" },
    { key: "all", label: text.allSensors },
];
const DEFAULT_SETTINGS = {
    accent: "blue", refreshIntervalMs: 1000, sensorLayout: "list", launchCoach: false,
    entryView: "last", monitorSection: "cpu", gddr6Minutes: 10,
};
// GDDR6 monitoring as on the desktop: nothing is read until the player asks,
// and each live session is limited to the selected duration. The SMU it reads
// through is shared with the GPU governor and the CPU overclock, so it is not
// a setting that stays on. Module scope: the panel remounts with Quick Access.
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
            sensorLayout: parsed.sensorLayout === "grid" ? "grid" : "list",
            launchCoach: parsed.launchCoach === true,
            entryView: ENTRY_VIEW_OPTIONS.find(({ key }) => parsed.entryView === key)?.key ?? DEFAULT_SETTINGS.entryView,
            monitorSection: MONITOR_SECTIONS.find(({ key }) => parsed.monitorSection === key)?.key ?? DEFAULT_SETTINGS.monitorSection,
            gddr6Minutes: GDDR6_TIMEOUT_OPTIONS.find((value) => value === parsed.gddr6Minutes) ?? DEFAULT_SETTINGS.gddr6Minutes,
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
    settings: DEFAULT_SETTINGS,
    gddr6: { live: false, minutesLeft: 0, setLive: () => { }, merge: () => { } },
});
// The player's accent, for the surfaces that used to be a fixed green.
function useAccent() {
    return ACCENT_SWATCHES[SP_REACT.useContext(SettingsContext).settings.accent];
}
function SectionTitle({ title, trailing }) {
    return SP_JSX.jsxs("div", { className: "bc250-heading", children: [SP_JSX.jsx("h3", { children: title }), trailing] });
}
function Notice({ failure, dismiss }) {
    const [open, setOpen] = SP_REACT.useState(false);
    const view = describeFailure(failure);
    const details = failureDetails(view);
    const copy = async () => { toaster.toast({ title: view.code, body: await copyText(details) ? text.copied : text.copyFailed }); };
    return SP_JSX.jsxs("div", { role: "alert", style: { borderLeft: `2px solid ${tokens.colors.red}`, margin: "8px 0", padding: "4px 8px" }, children: [SP_JSX.jsx("div", { style: { display: "flex", gap: 7 }, children: SP_JSX.jsxs("div", { style: { minWidth: 0 }, children: [SP_JSX.jsx("b", { style: { fontSize: 13 }, children: view.title }), SP_JSX.jsx("div", { style: { color: tokens.colors.red, fontFamily: "monospace", fontSize: 13, marginTop: 3, overflowWrap: "anywhere" }, children: view.code }), SP_JSX.jsxs("div", { style: { color: tokens.colors.muted, fontSize: 13, marginTop: 4 }, children: [SP_JSX.jsxs("b", { children: [text.next, ":"] }), " ", view.hint] })] }) }), SP_JSX.jsx("div", { className: "bc250-profile-actions", children: SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: open ? text.hide : text.details, disabled: false, onActivate: () => setOpen(!open) }), open ? SP_JSX.jsx(Action, { label: text.copyDetails, disabled: false, onActivate: () => void copy() }) : null, SP_JSX.jsx(Action, { label: text.close, disabled: false, onActivate: dismiss })] }) }), open ? SP_JSX.jsx("pre", { style: { background: tokens.colors.console_bg, color: tokens.colors.red, fontSize: 13, margin: "7px 0 0", overflowWrap: "anywhere", padding: 6, whiteSpace: "pre-wrap" }, children: details }) : null] });
}
// The same failure where a full notice would crowd a card: title and code,
// optionally the helper's own reason, and the next step. Details stay in the
// notice at the top of the panel.
function InlineError({ failure, reason = false }) {
    const view = describeFailure(failure);
    const said = reason ? view.raw.replace(/^(?:ERR\s+)?(?:(?:QUICK_ACCESS_[A-Z0-9_]+|HARDWARE_CONTEXT):\s*)+/, "") : "";
    return SP_JSX.jsxs("div", { style: { background: tokens.colors.red_soft, border: `1px solid ${tokens.colors.red}`, borderRadius: 6, color: tokens.colors.red, fontSize: 13, lineHeight: 1.35, marginBottom: 7, overflowWrap: "anywhere", padding: "6px 8px" }, children: [SP_JSX.jsx("b", { children: view.title }), " \u00B7 ", SP_JSX.jsx("span", { style: { fontFamily: "monospace" }, children: view.code }), said ? SP_JSX.jsx("div", { style: { color: tokens.colors.muted, marginTop: 3 }, children: said }) : null, SP_JSX.jsx("div", { style: { color: tokens.colors.muted, marginTop: 3 }, children: view.hint })] });
}
function InlineConfirm({ message, confirmLabel, disabled, danger, confirm, cancel }) {
    return SP_JSX.jsxs(DFL.Focusable, { className: "bc250-callout", "flow-children": "down", onCancel: (event) => {
            event.preventDefault();
            event.stopPropagation();
            cancel();
        }, children: [SP_JSX.jsx("p", { className: "bc250-note", role: "status", children: message }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.cancel, disabled: false, focusOnMount: true, onActivate: cancel }), SP_JSX.jsx(Action, { label: confirmLabel, primary: true, danger: danger, disabled: disabled, onActivate: confirm })] })] });
}
// The installed governor's service, under the frequency controls it serves.
// Every change is confirmed first and read back by the root helper, which
// picks the unit itself and refuses while both governors run.
function GovernorServiceRow({ state, busy, execute }) {
    const target = state.gpu_service_target ?? "";
    const name = target === "oberon" ? "Oberon" : target === "cyan" ? "Cyan Skillfish" : "";
    const installed = Boolean(state.gpu_service_installed && target);
    const running = Boolean(state.gpu_service_active);
    const atBoot = Boolean(state.gpu_service_enabled);
    const conflict = Boolean(state.gpu_service_conflict);
    const [review, setReview] = SP_REACT.useState(null);
    const pending = review?.target === target ? review.enable : null;
    const mayEnable = installed && !conflict && !(running && atBoot);
    const mayDisable = installed && !conflict && (running || atBoot);
    const mayRestart = installed && !conflict;
    const confirmAction = () => {
        if (pending === null)
            return;
        setReview(null);
        void execute(`GPU · ${text.governorService}`, () => setGpuGovernorService(pending), "gpu");
    };
    return SP_JSX.jsxs("section", { children: [SP_JSX.jsx(SectionTitle, { title: text.governorService }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.enableService, disabled: busy || !mayEnable, onActivate: () => setReview({ enable: true, target }) }), SP_JSX.jsx(Action, { label: text.disableService, disabled: busy || !mayDisable, onActivate: () => setReview({ enable: false, target }) }), SP_JSX.jsx(Action, { label: text.restartService, fullWidth: true, disabled: busy || !mayRestart, onActivate: () => void execute(`GPU · ${text.restartService}`, restartGpuGovernorService, "gpu") })] }), pending === null ? null : SP_JSX.jsx(InlineConfirm, { message: (pending ? text.enableServiceHint : text.disableServiceHint).replace("{name}", name), confirmLabel: pending ? text.enableService : text.disableService, disabled: busy || !(pending ? mayEnable : mayDisable), danger: !pending, confirm: confirmAction, cancel: () => setReview(null) })] });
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
function CompactSlider({ label, value, suffix, min, max, step, disabled, onChange }) {
    return SP_JSX.jsxs("div", { className: "bc250-slider", children: [SP_JSX.jsxs("div", { style: { alignItems: "baseline", display: "flex", justifyContent: "space-between", marginBottom: -2 }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 13 }, children: label }), SP_JSX.jsxs("b", { style: { color: tokens.colors.text, fontSize: 13 }, children: [value, suffix] })] }), SP_JSX.jsx(DFL.SliderField, { label: "", layout: "below", childrenContainerWidth: "max", bottomSeparator: "none", highlightOnFocus: true, value: value, min: min, max: max, step: step, minimumDpadGranularity: step, validValues: "steps", showValue: false, disabled: disabled, onChange: onChange })] });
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
            } const next = draft.slice(); next[row] = selected ? next[row] & ~(1 << wgp) : next[row] | (1 << wgp); change(next); }, style: { alignItems: "center", background, border: `1px solid ${pending ? tokens.colors.amber : tokens.colors.border}`, color, display: "flex", flexDirection: "column", fontSize: 13, fontWeight: 700, height: 30, justifyContent: "center", lineHeight: 1, minWidth: 0, padding: 0, width: "100%" }, children: [SP_JSX.jsxs("span", { style: { color: tokens.colors.muted, fontSize: 13, opacity: .72 }, children: [row, ".", wgp] }), SP_JSX.jsx("span", { style: { color, marginTop: 2 }, children: token })] }, `${rowName}-${wgp}`);
    }));
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { boxSizing: "border-box", display: "grid", gap: 4, gridTemplateColumns: "repeat(5,minmax(0,1fr))", padding: 7, width: "100%" }, children: cells }), SP_JSX.jsx("div", { style: { color: tokens.colors.muted, display: "flex", fontSize: 13, gap: 8, margin: "6px 0" }, children: [[tokens.colors.green, "D+"], [tokens.colors.cyan, "S+"], [tokens.colors.amber, text.pending], [tokens.colors.red, "D!"]].map(([color, label]) => SP_JSX.jsxs("span", { style: { alignItems: "center", display: "flex", gap: 3 }, children: [SP_JSX.jsx("i", { style: { background: color, borderRadius: 2, height: 7, width: 7 } }), label] }, label)) })] });
}
function SensorReadings({ children }) {
    const { settings } = SP_REACT.useContext(SettingsContext);
    return SP_JSX.jsx("div", { className: "bc250-sensor-readings", "data-layout": settings.sensorLayout, children: children });
}
function MetricGrid({ tiles, status }) {
    return SP_JSX.jsxs("div", { style: { marginBottom: 8 }, children: [status ? SP_JSX.jsx("p", { className: "bc250-note", role: "status", children: status }) : null, SP_JSX.jsx(SensorReadings, { children: tiles.map(({ label, value }) => SP_JSX.jsx(Reading, { label: label, value: value }, label)) })] });
}
function SensorLayoutSelector({ value, onChange }) {
    return SP_JSX.jsxs("div", { className: "bc250-layout-control", children: [SP_JSX.jsx("span", { children: text.sensorLayout }), SP_JSX.jsx(SectionTabs, { label: text.sensorLayout, value: value, onChange: onChange, items: [
                    { key: "list", label: text.layoutList }, { key: "grid", label: text.layoutGrid },
                ] })] });
}
function UsageBar({ label, used, total, color }) {
    const percent = used != null && total != null && total > 0 ? Math.min(100, Math.round((used / total) * 100)) : null;
    return SP_JSX.jsxs("div", { className: "bc250-usage", children: [SP_JSX.jsx(Reading, { label: label, value: `${formatBytes(used)} / ${formatBytes(total)}${percent == null ? "" : ` · ${percent}%`}` }), percent != null ? SP_JSX.jsx("div", { className: "bc250-meter", role: "progressbar", "aria-label": label, "aria-valuenow": percent, children: SP_JSX.jsx("span", { style: { backgroundColor: color, width: `${percent}%` } }) }) : null] });
}
function StatusRow({ label, value, active }) {
    return SP_JSX.jsx(Reading, { label: label, value: value, tone: active === true ? tokens.colors.green : undefined });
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
    return SP_JSX.jsxs("div", { style: { padding: "2px 0 4px" }, children: [SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, marginBottom: 4 }, children: text.cpuCoresSummary.replace("{active}", String(active)).replace("{total}", String(groups.length)).replace("{threads}", String(cores.length)) }), SP_JSX.jsx(SensorReadings, { children: groups.map((group) => {
                    const locked = !group.threads.length;
                    const lead = locked ? undefined : busiest(group.threads);
                    const usage = group.threads.filter((entry) => entry.percent != null);
                    const load = usage.length ? Math.round(usage.reduce((sum, entry) => sum + (entry.percent ?? 0), 0) / usage.length) : null;
                    const clock = lead?.frequency_mhz != null ? `${(lead.frequency_mhz / 1000).toFixed(2)} GHz` : "—";
                    const value = locked ? text.cpuCoreLocked : `${clock} · ${load == null ? "—" : `${load}%`}`;
                    const tone = !locked && load != null && load >= 85 ? tokens.colors.red : !locked && load != null && load >= 60 ? tokens.colors.amber : tokens.colors.text;
                    return SP_JSX.jsx(Reading, { label: `Core ${group.id + 1}`, value: value, tone: locked ? tokens.colors.subtle : tone }, group.id);
                }) })] });
}
function Gddr6Switch() {
    const { gddr6 } = SP_REACT.useContext(SettingsContext);
    return SP_JSX.jsx("div", { style: { margin: "2px 0 6px" }, children: SP_JSX.jsx(SwitchRow, { label: text.memoryMonitoring, description: gddr6.live ? text.panelMinutesLeft.replace("{minutes}", String(gddr6.minutesLeft)) : undefined, checked: gddr6.live, onChange: gddr6.setLive }) });
}
// The switch sits OUTSIDE any ScrollStop: a ScrollStop is a Focusable with a
// no-op activate, and wrapped in one the controller landed on it and swallowed
// A -- the switch could be selected but never toggled. Only the read-only
// temperatures below it are a scroll stop.
function resolvedCpuCores(state) {
    if (state.cpu_cores?.length)
        return state.cpu_cores;
    const mhz = state.cpu_core_mhz ?? [];
    const usage = state.cpu_core_usage_percent ?? [];
    const count = Math.max(mhz.length, usage.length);
    if (!count)
        return [];
    return Array.from({ length: count }, (_, index) => ({
        core: index,
        frequency_mhz: mhz[index] ?? null,
        percent: usage[index] ?? null,
    }));
}
function Gddr6Panel({ state }) {
    const panelContext = SP_REACT.useContext(SettingsContext);
    const chips = new Map(state.gddr6_chips?.map((chip) => [chip.chip, chip.temperature_c]));
    const hasReadings = state.gddr6_display_present || chips.size > 0;
    if (!panelContext.gddr6.live && !hasReadings) {
        return SP_JSX.jsx("div", { style: { marginBottom: 6 }, children: SP_JSX.jsx(Gddr6Switch, {}) });
    }
    return SP_JSX.jsxs("div", { style: { marginBottom: 6 }, children: [SP_JSX.jsx(Gddr6Switch, {}), SP_JSX.jsx(ScrollStop, { children: !hasReadings
                    ? state.gddr6_patch_failure
                        ? SP_JSX.jsx(InlineError, { failure: state.gddr6_patch_failure, reason: true })
                        : SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, margin: "0 2px 6px" }, children: state.gddr6_reason === "GDDR6_PATCH_INACTIVE" ? text.gddr6Patching : text.gddr6Unavailable })
                    : SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(MetricGrid, { status: state.gddr6_waiting ? text.waitingForSample : undefined, tiles: [
                                    { label: "AVG", value: state.gddr6_average_c != null ? `${state.gddr6_average_c.toFixed(1)} °C` : "—" },
                                    { label: "HOTSPOT", value: state.gddr6_hotspot_c != null ? `${state.gddr6_hotspot_c.toFixed(1)} °C` : "—" },
                                ] }), SP_JSX.jsx(MetricGrid, { tiles: Array.from({ length: 8 }, (_, chip) => {
                                    const temperature = chips.get(chip);
                                    return { label: `Chip ${chip}`, value: temperature != null ? `${temperature.toFixed(1)} °C` : "—" };
                                }) })] }) })] });
}
// Give read-only groups a focus target so Steam scrolls them into view with the D-pad.
function ScrollStop({ children }) {
    return SP_JSX.jsx(DFL.Focusable, { tabIndex: 0, onActivate: () => undefined, style: { marginBottom: 6 }, children: children });
}
function ProfileRow({ title, detail, current, disabled, preferredFocus, onActivate }) {
    return SP_JSX.jsx(ListButton, { label: title, detail: detail, value: current ? text.panelSelected : undefined, current: current, disabled: disabled, preferredFocus: preferredFocus, onActivate: onActivate });
}
// 500 -> "0.5", 1850 -> "1.85", 2000 -> "2": gigahertz without trailing zeros.
const ghz = (mhz) => String(Number((mhz / 1000).toFixed(2)));
function Drawer({ children }) {
    return SP_JSX.jsx("div", { className: "bc250-drawer", children: children });
}
function Divider() {
    return SP_JSX.jsx("hr", { style: { border: 0, borderTop: "1px solid var(--bc250-divider)", margin: "8px 0" } });
}
function DisclosureRow({ label, value, open, onActivate, disabled = false, warn = false, className }) {
    return SP_JSX.jsx(ListButton, { label: label, value: value, className: ["bc250-disclosure-button", className].filter(Boolean).join(" "), warning: warn, expanded: open, disabled: disabled, onActivate: onActivate });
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
    const current = state.gpu_compatibility ?? null;
    const [open, setOpen] = SP_REACT.useState(false);
    const [draft, setDraft] = SP_REACT.useState(null);
    const [reviewedSignature, setReviewedSignature] = SP_REACT.useState(null);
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
    const choose = (patch) => {
        setReviewedSignature(null);
        setDraft({ ...value, ...patch });
    };
    const confirming = reviewedSignature === `${signature}/${keyOf(value)}`;
    const apply = () => {
        setReviewedSignature(null);
        void execute(`GPU · ${text.compatTitle}`, () => applyGpuCompatibility(value.set_method, value.usage_method, value.fix_metrics, value.fix_frequency, value.temp_read), "gpu");
    };
    return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: open ? (event) => {
            event.preventDefault();
            event.stopPropagation();
            setReviewedSignature(null);
            setOpen(false);
        } : undefined, children: [SP_JSX.jsx(DisclosureRow, { label: text.compatTitle, value: `${current.set_method === "smu" ? "SMU" : "Kernel"} · ${current.usage_method}`, open: open, warn: current.usage_method === "process", onActivate: () => { setReviewedSignature(null); setOpen(!open); } }), open ? SP_JSX.jsxs(Drawer, { children: [!cyanActive ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, margin: "0 2px 6px" }, children: text.compatNeedsCyan }) : null, cyanActive && !cyanRunningNow ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, margin: "0 2px 6px" }, children: text.compatStaged }) : null, SP_JSX.jsx(Choice, { label: text.compatSetMethod, disabled: busy || !cyanActive, value: value.set_method, onChange: (method) => choose({ set_method: method }), options: COMPAT_SET_METHODS.map((method) => ({ key: method, label: method === "smu" ? "SMU" : "Kernel" })) }), SP_JSX.jsx(Choice, { label: text.compatUsage, disabled: busy || !cyanActive, value: value.usage_method, onChange: (method) => choose({ usage_method: method }), options: COMPAT_USAGE_METHODS.map((method) => ({ key: method, label: method })) }), SP_JSX.jsx(Choice, { label: text.compatTemperature, disabled: busy || !cyanActive, value: value.temp_read, onChange: (method) => choose({ temp_read: method }), options: COMPAT_TEMP_READ_METHODS.map((method) => ({ key: method, label: method === "drm" ? "DRM" : "sysfs" })) }), value.usage_method === "process" ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, lineHeight: 1.35, margin: "-2px 2px 6px" }, children: text.compatProcessWarning }) : null, SP_JSX.jsx(Divider, {}), SP_JSX.jsx(SwitchRow, { label: text.compatFixMetrics, checked: value.fix_metrics, disabled: busy || !cyanActive, onChange: (checked) => choose({ fix_metrics: checked }) }), SP_JSX.jsx(SwitchRow, { label: text.compatFixFrequency, checked: value.fix_frequency, disabled: busy || !cyanActive, onChange: (checked) => choose({ fix_frequency: checked }) }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.35, margin: "2px 8px 8px" }, children: text.compatHint }), confirming ? SP_JSX.jsx(InlineConfirm, { message: text.compatConfirm, confirmLabel: text.compatApply, disabled: busy || !cyanActive || !changed, confirm: apply, cancel: () => setReviewedSignature(null) })
                        : SP_JSX.jsxs(ActionRow, { marginBottom: 2, children: [SP_JSX.jsx(Action, { label: text.compatApply, primary: true, disabled: busy || !cyanActive || !changed, onActivate: () => setReviewedSignature(`${signature}/${keyOf(value)}`) }), SP_JSX.jsx(Action, { label: text.voltageDiscard, disabled: busy || !changed, onActivate: () => setDraft(null) })] })] }) : null] });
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
    return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: open ? (event) => {
            event.preventDefault();
            event.stopPropagation();
            setOpen(false);
        } : undefined, children: [SP_JSX.jsx(DisclosureRow, { label: text.voltageLab, value: points.length ? levelLabel : text.unavailable, open: open, disabled: !points.length, onActivate: () => setOpen(!open) }), open ? SP_JSX.jsxs(Drawer, { children: [!cyanRunning ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, margin: "0 2px 6px" }, children: text.voltageNeedsCyan }) : null, SP_JSX.jsx(Choice, { label: text.voltageLab, disabled: busy || !cyanRunning, value: level == null ? null : String(level), onChange: (key) => { if (Number(key) !== level)
                            confirmLevel(Number(key)); }, options: VOLTAGE_LEVELS.map((value) => ({ key: String(value), label: value === 0 ? text.voltageGovernor : `+${value * 10} mV` })) }), SP_JSX.jsx("div", { style: { padding: "2px 8px" }, children: SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", children: points.map((point, index) => {
                                const value = valueOf(point);
                                const moved = value !== point.voltage;
                                const below = index > 0 ? valueOf(points[index - 1]) : 0;
                                const above = index < points.length - 1 ? valueOf(points[index + 1]) : 1210;
                                return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", style: { alignItems: "center", borderTop: index ? `1px solid ${tokens.colors.border_soft}` : "none", display: "grid", gap: 6, gridTemplateColumns: "minmax(0, 1fr) 32px max-content 32px", padding: "5px 0" }, children: [SP_JSX.jsxs("span", { style: { color: tokens.colors.muted, fontSize: 13, fontWeight: 650 }, children: [ghz(point.frequency), " GHz"] }), SP_JSX.jsx(PadButton, { label: "-5 mV", disabled: busy || !cyanRunning || value <= Math.max(floorOf(point), below), onActivate: () => nudge(point, -VOLTAGE_STEP_MV), className: "bc250-nudge", children: "\u2212" }), SP_JSX.jsxs("span", { style: { color: moved ? accent.focus : tokens.colors.text, fontSize: 13, fontWeight: 650, textAlign: "center" }, children: [value, " mV"] }), SP_JSX.jsx(PadButton, { label: "+5 mV", disabled: busy || !cyanRunning || value >= Math.min(floorOf(point) + VOLTAGE_MAX_ABOVE_DEFAULT_MV, above), onActivate: () => nudge(point, VOLTAGE_STEP_MV), className: "bc250-nudge", children: "+" })] }, point.frequency);
                            }) }) }), SP_JSX.jsxs(ActionRow, { marginBottom: 2, children: [SP_JSX.jsx(Action, { label: text.voltageApplyPoints, primary: true, disabled: busy || !cyanRunning || !changed.length, onActivate: confirmPoints }), SP_JSX.jsx(Action, { label: text.voltageDiscard, disabled: busy || !changed.length, onActivate: () => setDraft({}) })] })] }) : null] });
}
// Desktop defaults arrive with an English name, built in or exported with the
// card's name left untouched; show them in the panel's language.
const SHIPPED_CPU_NAMES = { board_average: "Average board", mid_point: "Mid point", safe_maximum: "Safe maximum" };
const cpuPresetName = (preset) => preset.default || SHIPPED_CPU_NAMES[preset.key] === preset.name ? { board_average: text.cpuPresetBoardAverage, mid_point: text.cpuPresetMidPoint, safe_maximum: text.cpuPresetSafeMaximum }[preset.key] ?? preset.name : preset.name;
// Monitoring › CPU: what a CPU run is doing while it runs, then the result on top.
// The player is not moved here; the run's progress is also in the CPU settings.
function cpuRunNotice(state, cpuRun) {
    const box = { alignItems: "center", background: tokens.colors.green_soft, border: `1px solid ${tokens.colors.green}`, borderRadius: 6, display: "flex", fontSize: 13, gap: 6, justifyContent: "space-between", marginBottom: 7, padding: "6px 8px" };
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
// The live voltage and the overclock's estimated VID are separate readings.
function heatTone(celsius, normal = tokens.colors.green) {
    if (celsius == null)
        return tokens.colors.text;
    return celsius >= 85 ? tokens.colors.red : celsius >= 75 ? tokens.colors.amber : normal;
}
function ChipOverview({ mhz, celsius, usage, millivolts }) {
    return SP_JSX.jsxs(SensorReadings, { children: [SP_JSX.jsx(Reading, { label: text.cpuNow, value: mhz == null ? "—" : `${(mhz / 1000).toFixed(2)} GHz` }), SP_JSX.jsx(Reading, { label: text.cpuTemperature, value: celsius == null ? "—" : `${celsius.toFixed(1)} °C`, tone: heatTone(celsius, tokens.colors.text) }), SP_JSX.jsx(Reading, { label: text.usage, value: usage == null ? "—" : `${usage}%` }), SP_JSX.jsx(Reading, { label: text.gpuVoltage, value: millivolts == null ? "—" : `${millivolts} mV` })] });
}
function CpuOverview({ state }) {
    return SP_JSX.jsx(ChipOverview, { mhz: state.cpu_frequency_mhz, celsius: state.cpu_temperature_c, usage: state.cpu_usage_percent, millivolts: state.cpu_voltage_mv });
}
function DetailSection({ title, status, statusOn, rows, children }) {
    return SP_JSX.jsxs("div", { children: [SP_JSX.jsx(SectionTitle, { title: title, trailing: status ? SP_JSX.jsx("small", { style: { color: statusOn ? tokens.colors.green : undefined }, children: status }) : undefined }), SP_JSX.jsx(SensorReadings, { children: rows.map(([name, value]) => SP_JSX.jsx(Reading, { label: name, value: value }, name)) }), children] });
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
    return SP_JSX.jsx(DetailSection, { title: text.cpuOcTitle, status: active ? text.enabled : text.disabled, statusOn: Boolean(active), rows: rows });
}
// A missing or unavailable sensor gets one line instead of four empty rows.
function RailVrm({ state, label, tiles }) {
    if (state.vrm_display_present)
        return SP_JSX.jsx(MetricGrid, { tiles: tiles, status: state.vrm_waiting ? text.waitingForSample : undefined });
    return SP_JSX.jsx(Reading, { label: label, value: text.vrmUnavailable });
}
function AceReading({ state }) {
    const game = useRunningGame();
    const percent = state.ace_busy_percent;
    const process = (percent ?? 0) > 0 ? game?.name || state.ace_process : "";
    const value = !state.ace_available ? "—"
        : percent == null ? text.aceMeasuring
            : `${percent}%${process ? ` · ${process}` : ""}`;
    return SP_JSX.jsx(Reading, { label: text.aceInUse, value: value });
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
    return SP_JSX.jsxs("div", { title: `${text.gpuResetsHint}\n${resets.label}`, style: { alignItems: "center", background: tokens.colors.amber_soft, borderRadius: 6, color: tokens.colors.amber, display: "flex", fontSize: 13, gap: 8, justifyContent: "space-between", marginBottom: 8, padding: "6px 10px" }, children: [SP_JSX.jsx("span", { children: text.gpuResets }), SP_JSX.jsx("b", { children: count })] });
}
function GpuMemoryBars({ state }) {
    const accent = useAccent();
    const mib = 1024 * 1024;
    return SP_JSX.jsxs("div", { style: { paddingTop: 4 }, children: [SP_JSX.jsx(UsageBar, { label: "VRAM", used: state.gpu_vram_used_mib != null ? state.gpu_vram_used_mib * mib : null, total: state.gpu_vram_total_mib != null ? state.gpu_vram_total_mib * mib : null, color: accent.focus }), SP_JSX.jsx(UsageBar, { label: "GTT", used: state.gpu_gtt_used_mib != null ? state.gpu_gtt_used_mib * mib : null, total: state.gpu_gtt_total_mib != null ? state.gpu_gtt_total_mib * mib : null, color: tokens.colors.cyan })] });
}
function GpuDetails({ state }) {
    const [open, setOpen] = SP_REACT.useState(false);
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
    return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: open ? (event) => {
            event.preventDefault();
            event.stopPropagation();
            setOpen(false);
        } : undefined, children: [SP_JSX.jsx(DisclosureRow, { label: text.gpuDetails, value: state.gpu_governor_label || undefined, open: open, onActivate: () => setOpen(!open) }), open ? SP_JSX.jsx(Drawer, { children: SP_JSX.jsx(SensorReadings, { children: rows.map(([label, value]) => SP_JSX.jsx(Reading, { label: label, value: value }, label)) }) }) : null] });
}
function GpuOverview({ state }) {
    return SP_JSX.jsx(ChipOverview, { mhz: state.gpu_core_mhz, celsius: state.gpu_temperature_c, usage: state.gpu_busy_percent, millivolts: state.gpu_voltage_mv });
}
function FanReadings({ state, showCurves = false }) {
    const [expanded, setExpanded] = SP_REACT.useState(null);
    const options = fanReadings(state);
    const presets = state.fan_profiles ?? [];
    const rows = fanChannels.map((channel) => {
        const option = options.find((item) => item.channel === channel);
        const fault = fanFault(option);
        const policyPreset = option?.policy_preset === "maximum" ? "boost" : option?.policy_preset;
        const mode = option ? fanModeText(option) : text.unavailable;
        const configured = policyPreset ? presetLabel(policyPreset, presets) : mode;
        const curve = option?.policy_points != null && option.policy_points > 0
            ? text.fanCurvePoints.replace("{count}", String(option.policy_points)) : undefined;
        const reading = option?.available
            ? [option.percent != null ? `${option.percent}%` : null, option.rpm != null ? `${option.rpm} RPM` : null].filter(Boolean).join(" · ")
            : option?.rpm != null ? `${option.rpm} RPM` : "";
        const title = state.fan_channel_labels?.[String(channel)] || fanTitle(channel, option);
        const description = option?.available ? [
            option.header, state.system_fan_policy ? configured : option.mode === "manual" ? text.fanModeFixed
                : option.mode === "automatic" ? text.fanModeFirmware : undefined,
            state.system_fan_policy && option.policy_percent != null ? `${option.policy_percent}%` : null,
            state.system_fan_policy ? curve : null,
        ].filter(Boolean).join(" · ") : undefined;
        const curves = showCurves ? option?.policy_curves ?? [] : [];
        return SP_JSX.jsxs("div", { className: "bc250-fan-channel", children: [curves.length ? SP_JSX.jsx(ListButton, { label: title, detail: description, value: reading || "—", expanded: expanded === channel, onActivate: () => setExpanded(expanded === channel ? null : channel) })
                    : SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Reading, { label: title, value: reading || "—" }), description ? SP_JSX.jsx("p", { className: "bc250-note", children: description }) : null] }), fault ? SP_JSX.jsx("p", { className: "bc250-note", role: "status", style: { color: tokens.colors.red }, children: fault }) : null, curves.length && expanded === channel ? SP_JSX.jsx(Drawer, { children: curves.map(({ source, points }, index) => SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx("p", { className: "bc250-note", children: source === "hottest" ? text.fanHottest : source === "board" ? text.board : source.toUpperCase() }), points.map(([temp, speed]) => SP_JSX.jsx(Reading, { label: `${temp} °C`, value: `${speed}%` }, temp))] }, index)) }) : null] }, channel);
    });
    return SP_JSX.jsxs("section", { children: [SP_JSX.jsx(SectionTitle, { title: text.fanPwmChannel }), showCurves ? rows : SP_JSX.jsx(SensorReadings, { children: rows })] });
}
function BoardReadings({ state }) {
    const rows = [
        [text.board, state.board_temperature_c],
        ["M.2", state.nvme_temperature_c],
        ["M.2 hotspot", state.nvme_hotspot_temperature_c],
        ["VRM MOS", state.vrm_mos_temperature_c],
    ];
    return SP_JSX.jsxs("div", { children: [SP_JSX.jsx(SectionTitle, { title: text.board }), SP_JSX.jsx(SensorReadings, { children: rows.map(([label, temperature]) => SP_JSX.jsx(Reading, { label: label, value: temperature == null ? "—" : `${temperature.toFixed(1)} °C`, tone: heatTone(temperature, tokens.colors.text) }, label)) })] });
}
function SystemMemoryReadings({ state }) {
    const ramTotal = state.memory_ram_total_bytes ?? null;
    const ramAvailable = state.memory_ram_available_bytes ?? null;
    const ramUsed = ramTotal != null && ramAvailable != null ? Math.max(0, ramTotal - ramAvailable) : null;
    const swapTotal = state.memory_swap_total_bytes ?? null;
    const swapFree = state.memory_swap_free_bytes ?? null;
    const swapUsed = swapTotal != null && swapFree != null ? Math.max(0, swapTotal - swapFree) : null;
    const compression = state.memory_zswap_enabled == null ? "—" : state.memory_zswap_enabled ? text.enabled : text.disabled;
    return SP_JSX.jsxs("div", { children: [SP_JSX.jsx(SectionTitle, { title: "RAM / Swap" }), SP_JSX.jsx(UsageBar, { label: "RAM", used: ramUsed, total: ramTotal, color: tokens.colors.green }), SP_JSX.jsx(UsageBar, { label: "Swap", used: swapUsed, total: swapTotal, color: tokens.colors.amber }), SP_JSX.jsx(UsageBar, { label: text.storage, used: state.storage_used_bytes ?? null, total: state.storage_total_bytes ?? null, color: tokens.colors.blue }), SP_JSX.jsxs(SensorReadings, { children: [SP_JSX.jsx(Reading, { label: text.memoryFree, value: formatBytes(ramAvailable) }), SP_JSX.jsx(Reading, { label: "zram", value: formatBytes(state.memory_zram_total_bytes) }), SP_JSX.jsx(Reading, { label: "zswap", value: compression })] })] });
}
function CollapsibleSection({ label, value, open, onToggle, children }) {
    return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: open ? (event) => {
            event.preventDefault();
            event.stopPropagation();
            onToggle();
        } : undefined, children: [SP_JSX.jsx(DisclosureRow, { label: label, value: value, open: open, onActivate: onToggle }), open ? SP_JSX.jsx(Drawer, { children: children }) : null] });
}
function matchesSensorFilter(sensor, filter) {
    if (filter === "all")
        return true;
    const hay = `${sensor.group} ${sensor.device}`.toLowerCase();
    if (filter === "cpu")
        return hay.includes("cpu") || hay.includes("bc-250") || hay.includes("k10temp") || hay.includes("zen");
    return hay.includes("gpu") || hay.includes("amdgpu") || hay.includes("skillfish") || hay.includes("cyan") || hay.includes("vram");
}
function SensorInventoryPanel({ interval, filter }) {
    const [devices, setDevices] = SP_REACT.useState([]);
    const [error, setError] = SP_REACT.useState("");
    const [device, setDevice] = SP_REACT.useState(null);
    SP_REACT.useEffect(() => {
        let current = true;
        let pending = false;
        const sample = async () => {
            if (pending)
                return;
            pending = true;
            try {
                const result = await withTimeout(getSensorInventory(), STATUS_TIMEOUT_MS);
                if (!current)
                    return;
                if (result.ok === false)
                    setError(failureLine(result));
                else {
                    setDevices(result.sensors ?? []);
                    setError("");
                }
            }
            catch (failure) {
                if (current)
                    setError(failureLine(failed(failure)));
            }
            finally {
                pending = false;
            }
        };
        void sample();
        const timer = globalThis.setInterval(() => void sample(), interval);
        return () => { current = false; globalThis.clearInterval(timer); };
    }, [interval]);
    const groups = new Map();
    for (const sensor of devices) {
        if (!matchesSensorFilter(sensor, filter))
            continue;
        const key = `${sensor.group}/${sensor.device}`;
        const group = groups.get(key);
        if (group)
            group.push(sensor);
        else
            groups.set(key, [sensor]);
    }
    if (!groups.size && !error)
        return null;
    return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: device ? (event) => {
            event.preventDefault();
            event.stopPropagation();
            setDevice(null);
        } : undefined, children: [error ? SP_JSX.jsx("p", { className: "bc250-note", role: "status", children: error }) : null, [...groups.entries()].map(([key, rows]) => SP_JSX.jsxs("div", { children: [SP_JSX.jsx(DisclosureRow, { label: rows[0].device, value: String(rows.length), open: device === key, onActivate: () => setDevice(device === key ? null : key) }), device === key ? SP_JSX.jsx(Drawer, { children: Array.from({ length: Math.ceil(rows.length / 6) }, (_, index) => SP_JSX.jsx(ScrollStop, { children: SP_JSX.jsx(SensorReadings, { children: rows.slice(index * 6, (index + 1) * 6).map((row) => SP_JSX.jsx(Reading, { label: row.fields.reduce((label, [field, value]) => label.replace(`{${field}}`, String(value)), row.label), value: row.value == null ? "—" : row.unit === "B" ? formatBytes(row.value) :
                                        `${new Intl.NumberFormat(undefined, { maximumFractionDigits: 3 }).format(row.value)} ${row.unit}` }, row.key)) }) }, index)) }) : null] }, key))] });
}
function MonitorTab({ state, cpuRun, onLayoutChange }) {
    const { settings } = SP_REACT.useContext(SettingsContext);
    const [section, setSection] = SP_REACT.useState(settings.monitorSection);
    const [openKey, setOpenKey] = SP_REACT.useState(() => settings.monitorSection === "gpu" ? "gpu" : settings.monitorSection === "cpu" ? "cpu" : null);
    const toggle = (key) => setOpenKey((current) => current === key ? null : key);
    const switchSection = (next) => {
        setSection(next);
        setOpenKey(next === "gpu" ? "gpu" : next === "cpu" ? "cpu" : null);
    };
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
    const powerTiles = [
        { label: text.inputVoltage.toUpperCase(), value: state.vrm_input_voltage_v != null ? `${state.vrm_input_voltage_v.toFixed(2)} V` : "—" },
        { label: text.totalPower.toUpperCase(), value: state.vrm_total_power_w != null ? `${state.vrm_total_power_w.toFixed(1)} W` : "—" },
    ];
    const cpuSummary = [
        state.cpu_frequency_mhz != null ? `${(state.cpu_frequency_mhz / 1000).toFixed(2)} GHz` : null,
        state.cpu_temperature_c != null ? `${state.cpu_temperature_c.toFixed(0)}°C` : null,
    ].filter(Boolean).join(" · ") || undefined;
    const gpuSummary = [
        state.gpu_core_mhz != null ? `${(state.gpu_core_mhz / 1000).toFixed(2)} GHz` : null,
        state.gpu_temperature_c != null ? `${state.gpu_temperature_c.toFixed(0)}°C` : null,
    ].filter(Boolean).join(" · ") || undefined;
    const powerSummary = state.vrm_total_power_w != null ? `${state.vrm_total_power_w.toFixed(1)} W` : undefined;
    const cores = resolvedCpuCores(state);
    const coreGroups = physicalCores(cores, state.cpu_physical_slots);
    const activeCoreCount = coreGroups.filter((group) => group.threads.length > 0).length;
    const gddr6Summary = state.gddr6_hotspot_c != null
        ? `${state.gddr6_hotspot_c.toFixed(0)}°C`
        : state.gddr6_available ? text.enabled : undefined;
    const ramSummary = state.memory_ram_total_bytes != null && state.memory_ram_available_bytes != null
        ? `${formatBytes(Math.max(0, state.memory_ram_total_bytes - state.memory_ram_available_bytes))} / ${formatBytes(state.memory_ram_total_bytes)}`
        : undefined;
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(SectionTitle, { title: text.monitoring }), SP_JSX.jsx(SectionTabs, { label: text.panelSensorGroup, items: MONITOR_SECTIONS, value: section, onChange: switchSection }), SP_JSX.jsx(SensorLayoutSelector, { value: settings.sensorLayout, onChange: onLayoutChange }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", children: [section === "cpu" || section === "all" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [cpuRunNotice(state, cpuRun), SP_JSX.jsxs(CollapsibleSection, { label: "CPU", value: cpuSummary, open: openKey === "cpu", onToggle: () => toggle("cpu"), children: [SP_JSX.jsx(CpuOverview, { state: state }), SP_JSX.jsx(CpuOcCard, { state: state })] }), SP_JSX.jsx(CollapsibleSection, { label: "CPU Cores", value: activeCoreCount ? `${activeCoreCount} / ${coreGroups.length}` : undefined, open: openKey === "cores", onToggle: () => toggle("cores"), children: cores.length
                                    ? SP_JSX.jsx(CoreGrid, { cores: cores, slots: state.cpu_physical_slots })
                                    : SP_JSX.jsx("p", { className: "bc250-note", children: text.unavailable }) })] }) : null, section === "gpu" || section === "all" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsxs(CollapsibleSection, { label: "GPU", value: gpuSummary, open: openKey === "gpu", onToggle: () => toggle("gpu"), children: [SP_JSX.jsx(GpuOverview, { state: state }), SP_JSX.jsx(AceReading, { state: state }), SP_JSX.jsx(GpuResetNotice, { state: state }), SP_JSX.jsx(GpuMemoryBars, { state: state })] }), SP_JSX.jsx(CollapsibleSection, { label: text.memoryMonitoring, value: gddr6Summary, open: openKey === "gddr6", onToggle: () => toggle("gddr6"), children: SP_JSX.jsx(Gddr6Panel, { state: state }) })] }) : null, section === "all" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsxs(CollapsibleSection, { label: text.power, value: powerSummary, open: openKey === "power", onToggle: () => toggle("power"), children: [SP_JSX.jsx(RailVrm, { state: state, label: "VRM", tiles: powerTiles }), SP_JSX.jsx(RailVrm, { state: state, label: "VRM CPU", tiles: cpuVrmTiles }), SP_JSX.jsx(RailVrm, { state: state, label: "VRM GPU", tiles: gpuVrmTiles })] }), SP_JSX.jsxs(CollapsibleSection, { label: `${text.fans} & ${text.board}`, open: openKey === "cooling", onToggle: () => toggle("cooling"), children: [SP_JSX.jsx(FanReadings, { state: state }), SP_JSX.jsx(BoardReadings, { state: state })] }), SP_JSX.jsx(CollapsibleSection, { label: "RAM / Swap", value: ramSummary, open: openKey === "memory", onToggle: () => toggle("memory"), children: SP_JSX.jsx(SystemMemoryReadings, { state: state }) })] }) : null, section === "cpu" ? (SP_JSX.jsx(CollapsibleSection, { label: "VRM CPU", value: state.vrm_cpu_power_w != null ? `${state.vrm_cpu_power_w.toFixed(1)} W` : undefined, open: openKey === "vrm-cpu", onToggle: () => toggle("vrm-cpu"), children: SP_JSX.jsx(RailVrm, { state: state, label: "VRM CPU", tiles: cpuVrmTiles }) })) : null, section === "gpu" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(CollapsibleSection, { label: "VRM GPU", value: state.vrm_gpu_power_w != null ? `${state.vrm_gpu_power_w.toFixed(1)} W` : undefined, open: openKey === "vrm-gpu", onToggle: () => toggle("vrm-gpu"), children: SP_JSX.jsx(RailVrm, { state: state, label: "VRM GPU", tiles: gpuVrmTiles }) }), SP_JSX.jsx(GpuDetails, { state: state })] }) : null, section === "all" ? SP_JSX.jsx(GpuDetails, { state: state }) : null, SP_JSX.jsx(SensorInventoryPanel, { interval: settings.refreshIntervalMs, filter: section })] })] });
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
    const choiceLabel = (value) => value == null ? "—" : value === "default" ? text.ttmKernelDefault : `${value} GiB`;
    // amdgpu.gttsize would make a new limit do nothing: only taking ours off is allowed.
    const blockedByGttsize = ttm?.gtt_override != null && choice !== "default";
    const unchanged = choice == null || blockedByGttsize
        || (choice === "default" ? !restorable : choice === managedChoice && ttm?.legacy_pages == null);
    const note = (body, key) => SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, lineHeight: 1.4, margin: "0 2px 6px" }, children: body }, key);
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
        return error ? note(error, "error") : SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, margin: "0 2px 6px" }, children: text.ttmReading });
    const nextBoot = ttm.configured_pages != null
        ? `${formatBytes(ttm.configured_pages * pageSize)}${ttm.managed ? "" : ` · ${text.ttmSetElsewhereShort}`}`
        : text.ttmKernelDefault;
    const notes = [];
    if (!ttm.supported) {
        notes.push(note(ttm.reason || text.ttmUnavailable, "reason"));
        const manual = Object.entries(ttm.manual_arguments ?? {});
        if (manual.length && ttm.backend === "unsupported" && !/steamos/i.test(ttm.reason)) {
            notes.push(SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontFamily: "monospace", fontSize: 13, lineHeight: 1.5, margin: "0 2px 6px" }, children: manual.map(([gib, argument]) => SP_JSX.jsxs("div", { children: [gib, " GiB \u00B7 ", argument] }, gib)) }, "manual"));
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
    return SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.4, margin: "0 2px 6px" }, children: text.ttmHelp }), SP_JSX.jsx(StatusRow, { label: text.ttmNow, active: null, value: formatBytes(ttm.gtt_total_bytes) }), SP_JSX.jsx(StatusRow, { label: text.ttmNextBoot, active: null, value: nextBoot }), ttm.reboot_required ? SP_JSX.jsxs("div", { style: { alignItems: "center", background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, display: "flex", fontSize: 13, gap: 6, justifyContent: "space-between", marginBottom: 6, padding: "6px 8px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: text.vramPending }), SP_JSX.jsx("b", { style: { color: tokens.colors.amber }, children: text.vramRebootRequired })] }) : null, notes, canChoose ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Choice, { label: text.ttmTitle, value: choice, disabled: busy, options: choices.map((key) => ({ key, label: choiceLabel(key) })), onChange: setSelected }), SP_JSX.jsx("div", { style: { marginTop: 6, marginBottom: 10 }, children: SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.ttmApply, primary: true, disabled: busy || unchanged, onActivate: confirm }) }) })] }) : null] });
}
function CouchMemory({ busy }) {
    const [data, setData] = SP_REACT.useState(null);
    const [error, setError] = SP_REACT.useState("");
    const [selected, select] = SP_REACT.useState("");
    const [working, setWorking] = SP_REACT.useState(false);
    const workingRef = SP_REACT.useRef(false);
    const mountedRef = SP_REACT.useRef(true);
    SP_REACT.useEffect(() => {
        mountedRef.current = true;
        void couchMemory("status", "")
            .then((snapshot) => {
            if (!mountedRef.current)
                return;
            if (snapshot.ok === false)
                setError(failureLine(snapshot));
            else {
                setError("");
                setData(snapshot);
            }
        })
            .catch((failure) => { if (mountedRef.current)
            setError(failureLine(failed(failure))); });
        return () => { mountedRef.current = false; };
    }, []);
    if (error && !data) {
        return SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: text.couchMemoryTitle }), SP_JSX.jsx("p", { className: "bc250-note", role: "alert", style: { color: tokens.colors.red }, children: error })] });
    }
    if (!data?.available)
        return null;
    const entries = data.profiles ?? [];
    const choice = entries.find((entry) => entry.id === selected);
    const currentProfile = data.status?.profile;
    const pendingProfile = data.status?.reboot_required ? data.status.pending_profile : undefined;
    const change = (action) => {
        if (workingRef.current)
            return;
        DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.couchMemoryTitle, strDescription: action === "apply" ? choice?.summary || choice?.description || choice?.id || "" : text.couchRestore, onOK: () => {
                if (workingRef.current)
                    return;
                workingRef.current = true;
                setWorking(true);
                void couchMemory(action, choice?.id ?? "").then((result) => {
                    if (result.ok === false)
                        throw new Error(result.error || text.couchMemoryTitle);
                    if (mountedRef.current) {
                        setError("");
                        setData(result);
                    }
                }).catch((failure) => toaster.toast({ title: text.couchMemoryTitle, body: failureLine(failed(failure)) }))
                    .finally(() => { workingRef.current = false; if (mountedRef.current)
                    setWorking(false); });
            } }));
    };
    return SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: text.couchMemoryTitle }), SP_JSX.jsx(StatusRow, { label: text.current, active: null, value: currentProfile || "—" }), pendingProfile ? SP_JSX.jsx(StatusRow, { label: text.vramPending, active: null, value: pendingProfile }) : null, error ? SP_JSX.jsx("p", { className: "bc250-note", role: "alert", style: { color: tokens.colors.red }, children: error }) : null, SP_JSX.jsx(Choice, { label: text.couchApply, options: entries.map((entry) => ({ key: entry.id, label: entry.label || entry.id })), value: selected, onChange: select, disabled: busy || working }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.couchApply, primary: true, disabled: !choice || busy || working, onActivate: () => change("apply") }), SP_JSX.jsx(Action, { label: text.couchRestore, disabled: busy || working, onActivate: () => change("restore") })] })] });
}
function MemoryTab({ state, busy, execute }) {
    const vram = state.vram;
    const [memoryView, setMemoryView] = SP_REACT.useState("usage");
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
    SP_REACT.useEffect(() => { if (memoryView === "allocation")
        void loadTtm(); }, [loadTtm, memoryView, vramSizeKey]);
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
            void execute("BC250 VRAM", async () => {
                const result = await applyVramSize(vramTarget);
                if (result.ok !== false && vram?.boot_id) {
                    const record = { mb: vramTarget, bootId: vram.boot_id };
                    saveVramPending(record);
                    setVramPending(record);
                }
                return result;
            });
        } }));
    const ramTotal = state.memory_ram_total_bytes ?? null;
    const ramAvailable = state.memory_ram_available_bytes ?? null;
    const ramUsed = ramTotal != null && ramAvailable != null ? Math.max(0, ramTotal - ramAvailable) : null;
    const swapTotal = state.memory_swap_total_bytes ?? null;
    const swapFree = state.memory_swap_free_bytes ?? null;
    const swapUsed = swapTotal != null && swapFree != null ? Math.max(0, swapTotal - swapFree) : null;
    const mib = (value) => value == null ? null : value * 1048576;
    const mhz = (value) => value == null ? "—" : `${value} MHz`;
    const compression = state.memory_zswap_enabled == null ? "—" : state.memory_zswap_enabled ? text.enabled : text.disabled;
    return SP_JSX.jsxs("section", { children: [SP_JSX.jsx(SectionTitle, { title: text.memoryAndVideo }), SP_JSX.jsx(SectionTabs, { label: text.memoryAndVideo, value: memoryView, onChange: setMemoryView, items: [
                    { key: "usage", label: text.usage, icon: SP_JSX.jsx(LuMemoryStick, {}) },
                    { key: "graphics", label: text.memoryVideo, icon: SP_JSX.jsx(LuMonitor, {}) },
                    { key: "allocation", label: text.memoryAllocation, icon: SP_JSX.jsx(LuSlidersHorizontal, {}) },
                ] }), memoryView === "usage" ? SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", children: [SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { title: "RAM" }), SP_JSX.jsx(UsageBar, { label: text.usage, used: ramUsed, total: ramTotal, color: tokens.colors.green }), SP_JSX.jsx(Reading, { label: text.memoryFree, value: formatBytes(ramAvailable) })] }), SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { title: "Swap" }), SP_JSX.jsx(UsageBar, { label: text.usage, used: swapUsed, total: swapTotal, color: tokens.colors.amber }), SP_JSX.jsx(Reading, { label: "zram", value: formatBytes(state.memory_zram_total_bytes) }), SP_JSX.jsx(Reading, { label: "zswap", value: compression }), SP_JSX.jsx(Reading, { label: text.memoryBackingSwap, value: formatBytes(state.memory_backing_swap_total_bytes) })] }), SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { title: text.storage }), SP_JSX.jsx(UsageBar, { label: text.usage, used: state.storage_used_bytes ?? null, total: state.storage_total_bytes ?? null, color: tokens.colors.blue })] })] }) : null, memoryView === "graphics" ? SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", children: [SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { title: text.memoryVideo }), SP_JSX.jsx(UsageBar, { label: "VRAM", used: mib(state.gpu_vram_used_mib), total: mib(state.gpu_vram_total_mib), color: tokens.colors.cyan }), SP_JSX.jsx(UsageBar, { label: "GTT", used: mib(state.gpu_gtt_used_mib), total: mib(state.gpu_gtt_total_mib), color: tokens.colors.blue }), SP_JSX.jsx(Reading, { label: text.ttmLimit, value: formatBytes(state.memory_ttm_limit_bytes) })] }), SP_JSX.jsxs(ScrollStop, { children: [SP_JSX.jsx(SectionTitle, { title: text.gpuDetails }), SP_JSX.jsx(Reading, { label: text.gpuMemoryClock, value: mhz(state.gpu_memory_clock_mhz) }), SP_JSX.jsx(Reading, { label: text.gpuSocClock, value: mhz(state.gpu_soc_clock_mhz) }), SP_JSX.jsx(Reading, { label: text.gpuFabricClock, value: mhz(state.gpu_fabric_clock_mhz) }), SP_JSX.jsx(Reading, { label: "PCIe", value: state.gpu_pcie_link || "—" }), SP_JSX.jsx(Reading, { label: "VBIOS", value: state.gpu_vbios_version || "—" })] }), SP_JSX.jsx(Gddr6Panel, { state: state })] }) : null, memoryView === "allocation" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsxs("section", { className: "bc250-compact-section", children: [SP_JSX.jsx(SectionTitle, { title: text.vramPartition }), SP_JSX.jsx(Reading, { label: text.vramCurrentSize, value: vram?.active_mb != null ? vramSizeLabel(vram.active_mb) : vram?.uma_size_mb != null ? vramSizeLabel(vram.uma_size_mb) : "—" }), vramRebootPending ? SP_JSX.jsx(Reading, { label: text.vramPending, value: `${vramSizeLabel(pendingSize)} · ${text.vramRebootRequired}`, tone: tokens.colors.amber }) : null, !vramSupported ? SP_JSX.jsx("p", { className: "bc250-note", children: vram?.reason || text.vramUnavailable }) : SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Choice, { label: text.vramPartition, value: String(vramTarget), disabled: busy, options: vramPresets.map((mb) => ({ key: String(mb), label: vramSizeLabel(mb) })), onChange: (value) => setVramIndex(vramPresets.indexOf(Number(value))) }), SP_JSX.jsx("div", { className: "bc250-profile-actions", children: SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.vramApply, primary: true, disabled: busy || vramUnchanged, onActivate: confirmVram }) }) })] })] }), SP_JSX.jsxs("section", { children: [SP_JSX.jsx(SectionTitle, { title: text.ttmTitle }), SP_JSX.jsx(GpuMemoryLimit, { ttm: ttm, error: ttmError, busy: busy, execute: execute, onState: (next) => { setTtm(next); setTtmError(null); } })] }), SP_JSX.jsx(CouchMemory, { busy: busy })] }) : null] });
}
const panelPages = [
    { key: "monitor", get label() { return text.monitoring; }, icon: SP_JSX.jsx(LuActivity, {}) },
    { key: "game", get label() { return text.perGameProfiles; }, icon: SP_JSX.jsx(LuGamepad2, {}) },
    { key: "sleep", get label() { return text.sleepTab; }, icon: SP_JSX.jsx(LuMoon, {}) },
    { key: "gpu", label: "GPU", separated: true, icon: SP_JSX.jsx(LuMicrochip, {}) },
    { key: "cpu", label: "CPU", icon: SP_JSX.jsx(LuCpu, {}) },
    { key: "fan", get label() { return text.fans; }, icon: SP_JSX.jsx(LuFan, {}) },
    { key: "cu", get label() { return text.compute; }, icon: SP_JSX.jsx(LuGrid3X3, {}) },
    { key: "memory", get label() { return text.memoryAndVideo; }, icon: SP_JSX.jsx(LuMemoryStick, {}) },
    { key: "boot", get label() { return text.bootParameters; }, icon: SP_JSX.jsx(LuListStart, {}) },
    { key: "reports", get label() { return text.reportsTab; }, separated: true, icon: SP_JSX.jsx(LuTriangleAlert, {}) },
    { key: "settings", get label() { return text.settingsTab; }, icon: SP_JSX.jsx(LuSettings, {}) },
];
// Remember the last page for users who choose to resume where they left off.
let rememberedPage = "home";
function PanelMenu({ previous, restoreFocus, open }) {
    const game = useRunningGame();
    return SP_JSX.jsx("nav", { "aria-label": text.panelQuick, children: SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", className: "bc250-menu", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, children: panelPages.map(({ key, label, icon, separated }) => SP_JSX.jsx(ListButton, { label: label, icon: icon, className: separated ? "bc250-menu-button bc250-menu-start" : "bc250-menu-button", detail: key === "game" ? game?.name : undefined, preferredFocus: key === previous, focusOnMount: restoreFocus && key === previous, onActivate: () => open(key) }, key)) }) });
}
function Content() {
    const [, setLanguageTick] = SP_REACT.useState(0);
    SP_REACT.useEffect(() => subscribeQuickAccessLanguage(() => setLanguageTick((n) => n + 1)), []);
    const [state, setState] = SP_REACT.useState({});
    const [settings, setSettingsState] = SP_REACT.useState(() => loadSettings());
    const setSettings = SP_REACT.useCallback((next) => { setSettingsState(next); saveSettings(next); }, []);
    const accent = ACCENT_SWATCHES[settings.accent];
    const [page, setPage] = SP_REACT.useState(() => settings.entryView === "last" ? rememberedPage : settings.entryView);
    const previousPage = SP_REACT.useRef("monitor");
    const navigated = SP_REACT.useRef(false);
    const openPage = (next) => {
        if (next === page)
            return;
        if (page !== "home")
            previousPage.current = page;
        navigated.current = true;
        rememberedPage = next;
        setPage(next);
    };
    const [loaded, setLoaded] = SP_REACT.useState(false);
    const [busyLocal, setBusy] = SP_REACT.useState(false);
    // An operation this mounted panel did not start (it began before a
    // remount) still blocks every control until the backend reports it done.
    const busy = busyLocal || Boolean(state.operation_in_progress);
    const [stale, setStale] = SP_REACT.useState(false);
    const [feedback, setFeedback] = SP_REACT.useState(null);
    // Why the last refresh failed, so "stale" can say which code it is.
    const [staleFailure, setStaleFailure] = SP_REACT.useState(null);
    const [highOpen, setHighOpen] = SP_REACT.useState(false);
    const [highSelection, setHighSelection] = SP_REACT.useState(0);
    const [cuDraft, setCuDraft] = SP_REACT.useState(masksFromTarget(24));
    const [cuConflict, setCuConflict] = SP_REACT.useState(false);
    const [fanChannel, setFanChannel] = SP_REACT.useState(2);
    const [fanDuty, setFanDuty] = SP_REACT.useState(50);
    const [fanView, setFanView] = SP_REACT.useState("overview");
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
    SP_REACT.useEffect(() => { void refresh("initial"); const timer = globalThis.setInterval(() => void refresh("poll"), settings.refreshIntervalMs); return () => globalThis.clearInterval(timer); }, [refresh, settings.refreshIntervalMs]);
    const sampleCpuTelemetry = SP_REACT.useCallback(async () => {
        if (cpuTelemetryRefreshing.current)
            return;
        cpuTelemetryRefreshing.current = true;
        try {
            const result = await withTimeout(getCpuTelemetry(), STATUS_TIMEOUT_MS);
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
        let received = false;
        let fields = {};
        let legacyProfiles;
        try {
            const { ok, protocol: _protocol, error: _error, error_code: _code, diagnosis: _diagnosis, fan_profiles: helperProfiles, ...snapshot } = await withTimeout(getMonitorSnapshot(), STATUS_TIMEOUT_MS);
            if (ok !== false) {
                received = true;
                fields = snapshot;
                legacyProfiles = helperProfiles;
            }
        }
        catch {
            // Same trade-off as sampleCpuTelemetry: a missed passive sample just
            // retries on the next tick, so it fails silently rather than surfacing a toast.
        }
        finally {
            monitorSensorsRefreshing.current = false;
        }
        if (!received)
            return;
        if (fields.vrm_available)
            lastVrmSample.current = rememberSensorSample(VRM_VALUES, fields);
        const readings = displaySensorSample(VRM_VALUES, lastVrmSample.current);
        setState((current) => {
            const present = Boolean(current.vrm_display_present || fields.vrm_available || fields.vrm_driver_present);
            return {
                ...current, ...fields, ...readings,
                fan_profiles: !current.system_fan_shared_profiles && legacyProfiles ? legacyProfiles : current.fan_profiles,
                fan_samples: fields.fan_samples, vrm_display_present: present, vrm_waiting: present && !fields.vrm_available,
            };
        });
    }, []);
    // Independent of busy/cpuOperation on purpose: this is what keeps
    // Monitorización and Memoria y Video alive while a long board operation
    // (e.g. a ~920 s cpu-detect) holds status()'s own helper lock. Without
    // this, both tabs simply froze on stale "—" values for that whole time.
    const needsMonitorPolling = page === "monitor" || page === "memory" || page === "cpu" || page === "fan";
    SP_REACT.useEffect(() => {
        if (!needsMonitorPolling)
            return;
        void sampleMonitorSensors();
        const timer = globalThis.setInterval(() => void sampleMonitorSensors(), settings.refreshIntervalMs);
        return () => globalThis.clearInterval(timer);
    }, [sampleMonitorSensors, settings.refreshIntervalMs, needsMonitorPolling]);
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
        gddr6LiveUntil = on ? Date.now() + settings.gddr6Minutes * 60_000 : 0;
        lastGddr6Sample.current = null;
        setState((current) => ({
            ...current, ...displaySensorSample(MEMORY_VALUES, null), gddr6_display_present: false, gddr6_waiting: false,
        }));
        setGddr6Now(Date.now());
    }, [settings.gddr6Minutes]);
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
        let received = false;
        let fields = {};
        try {
            const { ok, protocol: _protocol, error: _error, error_code: _code, diagnosis: _diagnosis, ...snapshot } = await withTimeout(getGddr6Sensors(), STATUS_TIMEOUT_MS);
            if (ok !== false) {
                received = true;
                fields = snapshot;
            }
        }
        catch {
            // Same trade-off as sampleMonitorSensors: a missed passive sample just
            // retries on the next tick.
        }
        finally {
            gddr6Refreshing.current = false;
        }
        if (session !== gddr6LiveUntil || Date.now() >= session || !received)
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
        const timer = globalThis.setInterval(() => void sampleGddr6(), settings.refreshIntervalMs);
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
    const liveFan = fanReadings(state).find((option) => option.channel === fanChannel);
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
    const fanWritesBlocked = Boolean(state.system_fan_external) || state.system_fan_override_source === "desktop";
    const fanMin = Math.max(limits?.fan?.percent_range?.[0] ?? 20, fanPump ? PUMP_FLOOR_PERCENT : 0);
    const fanMax = limits?.fan?.percent_range?.[1] ?? 100;
    const fanStep = limits?.fan?.percent_step ?? 5;
    const selectedEstimatedVid = estimateCpuVid(cpuFrequency, cpuScale, cpuBounds?.vid_model);
    const activeMatchesTarget = cpuManual
        ? Boolean(activeCpu?.persistable && activeCpu.mode === "manual" && activeCpu.frequency === cpuFrequency && activeCpu.scale === cpuScale)
        : Boolean(activeCpu?.persistable && activeCpu.mode === "automatic" && detectedCpu?.requested_frequency === cpuFrequency && detectedCpu.requested_vid === cpuVid && detectedCpu.requested_temperature === cpuTemperature);
    const confirmCpu = (mode) => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: mode === "detect" ? (cpuManual ? text.cpuApplyManual : text.cpuApplyAuto) : text.install, strDescription: mode === "detect"
            ? cpuManual
                ? `${cpuFrequency} MHz · ${text.cpuScale} ${cpuScale} · VID ${text.estimated} ${selectedEstimatedVid ?? "—"} mV · ${cpuLimit}°C. ${text.manualApplyWarning}`
                : `${cpuFrequency} MHz · ${text.cpuVoltage} ${cpuVid} mV · ${cpuLimit}°C. ${text.automaticApplyWarning}`
            : `${activeCpu?.frequency ?? "—"} MHz · ${text.cpuScale} ${activeCpu?.scale ?? "—"} · ${activeCpu?.estimated_vid ?? "—"} mV ${text.estimated} · ${activeCpu?.temperature ?? cpuLimit}°C. ${text.installExactProfile}`, strOKButtonText: mode === "detect" ? (cpuManual ? text.cpuApplyManual : text.cpuApplyAuto) : text.install, onOK: () => {
            // The player stays where they are: this tab shows the run's progress itself.
            void execute("BC250 CPU", mode === "detect" ? (cpuManual ? () => applyCpuScale(cpuFrequency, cpuScale) : () => applyCpuTuning(cpuFrequency, cpuVid, cpuTemperature)) : installCpuService, "cpu", mode === "detect" ? { target: cpuFrequency, manual: cpuManual } : undefined);
        } }));
    const subBackRef = SP_REACT.useRef(null);
    const goBack = () => {
        if (subBackRef.current?.())
            return;
        openPage("home");
    };
    return SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", className: page === "cu" ? "bc250-panel bc250-cu" : "bc250-panel", style: accentStyle(accent), onCancel: page === "home" ? undefined : (event) => {
            event.preventDefault();
            event.stopPropagation();
            goBack();
        }, children: [SP_JSX.jsx(PanelStyles, {}), SP_JSX.jsx(KeepNativeFocus.Provider, { value: page === "cu", children: SP_JSX.jsxs(SettingsContext.Provider, { value: { settings, gddr6: gddr6Session }, children: [stale ? SP_JSX.jsxs("p", { role: "status", className: "bc250-note", style: { color: tokens.colors.amber }, children: [text.stale, staleFailure ? ` · ${describeFailure(staleFailure).code}` : ""] }) : null, feedback ? SP_JSX.jsx(Notice, { failure: feedback, dismiss: () => setFeedback(null) }) : null, page === "home" ? SP_JSX.jsx(PanelMenu, { open: openPage, previous: previousPage.current, restoreFocus: navigated.current }) : SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(ListButton, { className: "bc250-back", icon: SP_JSX.jsx(LuArrowLeft, {}), label: text.panelBack, preferredFocus: true, focusOnMount: navigated.current, onActivate: goBack }), busy && page !== "settings" && !(page === "cpu" && cpuOperation) ? SP_JSX.jsx("p", { className: "bc250-note", role: "status", children: text.operationInProgress }) : null] }), page === "monitor" ? SP_JSX.jsx(MonitorTab, { state: state, onLayoutChange: (sensorLayout) => setSettings({ ...settings, sensorLayout }), cpuRun: cpuOperation ? { target: cpuOperation.target, elapsed: cpuElapsed } : null }) : null, page === "memory" ? SP_JSX.jsx(MemoryTab, { state: state, busy: busy, execute: execute }) : null, page === "boot" ? SP_JSX.jsx(BootParameters, { busy: busy }) : null, page === "sleep" ? SP_JSX.jsx(SleepTab, {}) : null, page === "game" ? SP_JSX.jsx(GameProfiles, { state: state, busy: busy, registerBack: (fn) => { subBackRef.current = fn; } }) : null, page === "reports" ? SP_JSX.jsx(ReportsTab, {}) : null, page === "settings" ? SP_JSX.jsx(SettingsTab, { settings: settings, setSettings: setSettings }) : null, page === "gpu" ? SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: "GPU", trailing: governorName ? SP_JSX.jsx("span", { style: { color: tokens.colors.subtle, fontSize: 13 }, children: governorName }) : undefined }), !loaded ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, marginBottom: 6 }, children: text.loadingGpu }) : SP_JSX.jsxs(SP_JSX.Fragment, { children: [gpuReady && state.gpu_dbus_responsive === false ? SP_JSX.jsxs("div", { style: { color: tokens.colors.amber, fontSize: 13, marginBottom: 6 }, children: [text.governorUnresponsive, " ", SP_JSX.jsx("span", { style: { fontFamily: "monospace" }, children: state.gpu_dbus_diagnosis?.code ?? "QUICK_ACCESS_GPU_DBUS" })] }) : null, !gpuReady ? SP_JSX.jsx("div", { style: { color: state.gpu_governor === "conflict" ? tokens.colors.red : tokens.colors.amber, fontSize: 13, marginBottom: 6 }, children: state.gpu_governor === "conflict" ? text.governorConflict : state.gpu_service_installed ? text.governorStopped : text.governorMissing }) : null, SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { marginBottom: 6 }, children: activeGpuProfiles.map((profile) => {
                                                const current = state.gpu_range?.[0] === profile.min && state.gpu_range?.[1] === profile.max && (state.gpu_governor !== "cyan" || state.gpu_performance_enabled === false);
                                                const unavailable = profile.unavailable_reason ?? (!state.gpu_allowed_range || state.gpu_allowed_range[0] > profile.min || profile.max > state.gpu_allowed_range[1] ? "QUICK_ACCESS_GPU_ALLOWED" : undefined);
                                                return SP_JSX.jsx(ProfileRow, { title: gpuProfileName(profile), detail: `${ghz(profile.min)}–${ghz(profile.max)} GHz${unavailable ? ` · ${text.unavailable} (${unavailable})` : ""}`, current: current, disabled: busy || !gpuReady || Boolean(unavailable), preferredFocus: profile.key === (state.gpu_governor === "oberon" ? "oberon-1850" : "balanced"), onActivate: () => { void execute(`GPU · ${profile.name}`, () => applyGpuProfile(profile.key), "gpu"); } }, profile.key);
                                            }) }), points.length || state.gpu_governor === "cyan" ? SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: highOpen ? (event) => {
                                                event.preventDefault();
                                                event.stopPropagation();
                                                setHighOpen(false);
                                            } : undefined, children: [SP_JSX.jsx(DisclosureRow, { label: text.more, value: points.length ? text.enabled : text.disabled, open: highOpen, disabled: busy || !gpuReady, onActivate: () => setHighOpen(!highOpen) }), highOpen ? SP_JSX.jsxs(Drawer, { children: [SP_JSX.jsx(HighPointsSwitch, { state: state, busy: busy, execute: execute }), points.length ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Divider, {}), SP_JSX.jsx(DFL.Focusable, { "flow-children": "grid", className: "bc250-freq-grid", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, children: points.map((point, index) => {
                                                                        const current = point.frequency === liveHighPoint?.frequency;
                                                                        const allowed = Boolean(state.gpu_allowed_range && point.frequency <= state.gpu_allowed_range[1]);
                                                                        return SP_JSX.jsxs(PadButton, { className: "bc250-freq-tile", current: current, disabled: busy || !gpuReady || !allowed, preferredFocus: current || (!liveHighPoint && index === 0), onActivate: () => { if (!current)
                                                                                void execute(`GPU · ${governorName || text.advanced}`, () => applyGpuSafePoint(point.frequency), "gpu"); }, children: [SP_JSX.jsxs("span", { children: [ghz(point.frequency), " GHz"] }), SP_JSX.jsxs("small", { children: [point.voltage, " mV"] })] }, point.frequency);
                                                                    }) })] }) : null] }) : null] }) : null, SP_JSX.jsx(VoltageLab, { state: state, busy: busy, execute: execute }), SP_JSX.jsx(CyanCompatibility, { state: state, busy: busy, execute: execute }), SP_JSX.jsx(GovernorServiceRow, { state: state, busy: busy, execute: execute })] })] }) : null, page === "cu" ? SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: text.compute, trailing: SP_JSX.jsxs("b", { style: { color: accent.focus, fontSize: 13 }, children: [draftCUs, "/40 ", text.target] }) }), state.cu_kernel_managed ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, marginBottom: 6 }, children: text.cuKernelManaged }) : null, state.cu_snapshot_warning ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, marginBottom: 6 }, children: text.snapshotWarning }) : null, cuConflict ? SP_JSX.jsxs("div", { style: { background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.amber}`, borderRadius: 6, color: tokens.colors.amber, fontSize: 13, marginBottom: 6, padding: 6 }, children: [text.external, SP_JSX.jsx("div", { style: { marginTop: 5 }, children: SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.restore, disabled: busy, onActivate: () => { dirty.current.cu = false; setCuConflict(false); setCuDraft(liveMasks); } }), SP_JSX.jsx(Action, { label: text.keep, disabled: busy, onActivate: () => setCuConflict(false) })] }) })] }) : null, topology ? SP_JSX.jsx(CuMatrix, { live: liveMasks, driver: driverMasks, draft: cuDraft, disabled: busy || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed)), change: (masks) => { dirty.current.cu = true; setCuConflict(false); setCuDraft(masks); }, minimum: () => toaster.toast({ title: text.compute, body: text.safeCuMinimum }) }) : SP_JSX.jsx("div", { style: { color: loaded ? tokens.colors.amber : tokens.colors.subtle, fontSize: 13, marginBottom: 6 }, children: loaded ? text.topologyUnavailable : text.loadingTopology }), SP_JSX.jsxs("div", { style: { minHeight: 78, width: "100%" }, children: [SP_JSX.jsxs(ActionRow, { marginBottom: 6, children: [SP_JSX.jsx(Action, { label: text.applyChanges, primary: true, disabled: busy || !topology || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed)) || sameMasks(cuDraft, liveMasks), onActivate: () => void execute("BC250 CU", () => applyCuTable(cuDraft), "cu") }), SP_JSX.jsx(Action, { label: text.save, disabled: busy || !topology || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed)), onActivate: () => void execute("BC250 CU", () => saveCuTable(cuDraft), "cu") })] }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.install, disabled: busy || Boolean(state.cu_kernel_managed) || Boolean(state.cu_service_installed) || !validMasks(state.cu_saved_masks ?? undefined), onActivate: () => void execute("BC250 CU", installCuService, "cu") }), SP_JSX.jsx(Action, { label: text.remove, danger: true, disabled: busy || !state.cu_service_installed, onActivate: () => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.remove, strDescription: text.liveRoutingUnchanged, strOKButtonText: text.remove, bDestructiveWarning: true, onOK: () => void execute("BC250 CU", removeCuService, "cu") })) })] })] })] }) : null, page === "cpu" ? SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: "CPU" }), cpuError ? SP_JSX.jsx(InlineError, { failure: cpuError }) : null, cpuOperation ? SP_JSX.jsxs("div", { role: "status", "aria-live": "polite", style: { background: accent.focus_soft, border: `1px solid ${accent.focus}`, borderRadius: 7, marginBottom: 7, padding: "8px 9px" }, children: [SP_JSX.jsxs("div", { style: { alignItems: "center", display: "flex", gap: 7 }, children: [SP_JSX.jsx("span", { style: { background: accent.focus, borderRadius: "50%", boxShadow: `0 0 0 3px ${accent.focus_soft}`, height: 7, width: 7 } }), SP_JSX.jsx("b", { style: { color: accent.focus, flex: 1, fontSize: 13 }, children: text.cpuApplying }), SP_JSX.jsxs("span", { style: { color: tokens.colors.subtle, fontSize: 13 }, children: [text.elapsed, ": ", cpuElapsed, "s"] })] }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, margin: "4px 0 7px 14px" }, children: text.cpuPleaseWait }), SP_JSX.jsxs("div", { style: { display: "grid", gap: 5, gridTemplateColumns: "1fr 1fr" }, children: [SP_JSX.jsxs("div", { style: { padding: "5px 7px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.muted, display: "block", fontSize: 13 }, children: text.cpuLiveClock }), SP_JSX.jsxs("b", { style: { fontSize: 12 }, children: [state.cpu_frequency_mhz ?? "—", " MHz"] })] }), SP_JSX.jsxs("div", { style: { padding: "5px 7px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.muted, display: "block", fontSize: 13 }, children: text.cpuTarget }), SP_JSX.jsxs("b", { style: { fontSize: 12 }, children: [cpuOperation.target, " MHz"] })] })] })] }) : null, !loaded ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, margin: "0 2px 7px" }, children: text.loadingCpu })
                                    : !cpuReady ? SP_JSX.jsx("div", { style: { color: state.cpu_tuning_source === "detector-required" ? tokens.colors.subtle : tokens.colors.red, fontSize: 13, margin: "0 2px 7px" }, children: state.cpu_tuning_source === "stress-unavailable" ? text.stressMissing : (state.cpu_tuning_source === "detector-required" ? text.cpuNeedsDetection : (state.cpu_tuning_source === "helper-unavailable" ? text.cpuHelperUnavailable : text.cpuStatusUnavailable)) })
                                        : null, loaded && !cpuReady && state.cpu_tuning_error && state.cpu_tuning_source !== "detector-required" ? SP_JSX.jsx("div", { style: { color: tokens.colors.muted, fontSize: 13, margin: "-3px 2px 7px", overflowWrap: "anywhere" }, children: failureLine({ error: state.cpu_tuning_error, diagnosis: state.cpu_tuning_diagnosis }) }) : null, state.cpu_profiles?.length ? SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", navEntryPreferPosition: DFL.NavEntryPositionPreferences.PREFERRED_CHILD, style: { marginBottom: 7 }, children: state.cpu_profiles.map((preset) => {
                                        const presetTemperature = preset.temperature ?? 90;
                                        const current = !cpuManual && cpuFrequency === preset.frequency && cpuVid === preset.vid && cpuTemperature === presetTemperature;
                                        return SP_JSX.jsx(ProfileRow, { title: cpuPresetName(preset), detail: `${ghz(preset.frequency)} GHz · ${presetTemperature}°C`, current: current, disabled: busy || !cpuReady, onActivate: () => { setCpuFrequency(preset.frequency); setCpuVid(preset.vid); setCpuTemperature(presetTemperature); setCpuManual(false); dirty.current.cpu = true; } }, preset.key);
                                    }) }) : null, detectedCpu?.ready ? SP_JSX.jsxs("div", { style: { alignItems: "center", background: tokens.colors.green_soft, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, display: "flex", fontSize: 13, gap: 6, justifyContent: "space-between", marginBottom: 6, padding: "6px 8px" }, children: [SP_JSX.jsx("span", { style: { color: tokens.colors.subtle }, children: text.cpuDetected }), SP_JSX.jsx("b", { style: { color: tokens.colors.green }, children: detectedCpuSummary })] }) : null, SP_JSX.jsxs("div", { style: { borderTop: `1px solid ${tokens.colors.border_soft}`, paddingTop: 7 }, children: [SP_JSX.jsx(CompactSlider, { label: text.cpuFrequency, value: cpuFrequency, suffix: " MHz", min: cpuMin, max: cpuMax, step: cpuStep, disabled: busy || !cpuReady, onChange: (value) => { setCpuFrequency(Math.max(cpuMin, Math.min(cpuMax, Math.round(value / cpuStep) * cpuStep))); dirty.current.cpu = true; } }), SP_JSX.jsx(CompactSlider, { label: text.cpuVoltage, value: cpuVid, suffix: " mV", min: vidMin, max: vidMax, step: vidStep, disabled: busy || !cpuReady || cpuManual, onChange: (value) => { setCpuVid(Math.max(vidMin, Math.min(vidMax, Math.round(value / vidStep) * vidStep))); dirty.current.cpu = true; } }), !cpuManual && cpuVid >= vidMax - 25 ? SP_JSX.jsx("div", { style: { color: tokens.colors.amber, fontSize: 13, lineHeight: 1.3, margin: "-2px 2px 7px" }, children: text.cpuVidCeiling }) : null, SP_JSX.jsx("div", { title: manualScaleDescription, style: { fontSize: 13, marginBottom: 4, overflow: "hidden" }, children: SP_JSX.jsx(SwitchRow, { label: text.cpuManual, checked: cpuManual, disabled: busy || !manualReady, onChange: (checked) => { setCpuManual(checked); if (checked && detectedCpu) {
                                                    setCpuScale(activeCpu?.frequency === detectedCpu.frequency ? (activeCpu.scale ?? detectedCpu.scale) : detectedCpu.scale);
                                                } dirty.current.cpu = true; } }) }), cpuManual && detectedCpu && !manualFrequencyReady ? SP_JSX.jsxs("div", { style: { color: tokens.colors.amber, fontSize: 13, lineHeight: 1.3, margin: "-2px 2px 7px" }, children: [text.cpuManualHelp, " \u00B7 ", detectedCpu.frequency, " MHz"] }) : null, SP_JSX.jsx(CompactSlider, { label: text.cpuScale, value: cpuScale, suffix: "", min: scaleMin, max: scaleMax, step: 1, disabled: busy || !cpuManual || !manualFrequencyReady, onChange: (value) => { setCpuScale(Math.max(scaleMin, Math.min(scaleMax, Math.round(value)))); dirty.current.cpu = true; } }), cpuManual ? SP_JSX.jsxs("div", { style: { color: tokens.colors.disabled_text, display: "flex", fontSize: 13, justifyContent: "space-between", margin: "0 2px 7px" }, children: [SP_JSX.jsx("span", { children: `${text.cpuScale}: ${scaleMin}…${scaleMax}` }), SP_JSX.jsx("span", { children: `~${selectedEstimatedVid ?? "—"} mV` })] }) : null, SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: cpuManual ? text.cpuApplyManual : text.cpuApplyAuto, primary: true, disabled: busy || !cpuReady || (cpuManual && (!manualFrequencyReady || (selectedEstimatedVid ?? 0) > vidMax)), onActivate: () => confirmCpu("detect") }) })] }), SP_JSX.jsx("div", { style: { marginTop: 6, minHeight: 36 }, children: SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.install, disabled: busy || !activeMatchesTarget || Boolean(state.cpu_service_enabled), onActivate: () => confirmCpu("install") }), SP_JSX.jsx(Action, { label: text.remove, danger: true, disabled: busy || (!state.cpu_service_installed && !state.cpu_service_enabled), onActivate: () => DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.remove, strDescription: text.serviceRemovedBootProfile, strOKButtonText: text.remove, bDestructiveWarning: true, onOK: () => void execute("BC250 CPU", removeCpuService, "cpu") })) })] }) })] }) : null, page === "fan" ? SP_JSX.jsxs("section", { className: "bc250-fan-page", children: [SP_JSX.jsx(SectionTitle, { title: text.fans }), SP_JSX.jsx(SectionTabs, { label: text.fans, value: fanView, onChange: setFanView, items: [
                                        { key: "overview", label: text.fanOverview, icon: SP_JSX.jsx(LuFan, {}) },
                                        { key: "manual", label: text.fanManualShort, icon: SP_JSX.jsx(LuSlidersHorizontal, {}) },
                                    ] }), SP_JSX.jsx(Reading, { label: text.mode, value: state.system_fan_external ? text.fanExternalFailed
                                        : state.system_fan_override ? (state.system_fan_override_source === "desktop" ? text.fanDesktopOverride : text.fanDeckyOverride)
                                            : state.system_fan_policy ? text.fanDesktopControl : text.fanModeFirmware }), state.fan_desktop_mode ? SP_JSX.jsx(Reading, { label: text.fanDesktopPresets, value: state.fan_desktop_mode }) : null, state.system_fan_policy && state.system_fan_override && state.system_fan_override_source !== "desktop" ? SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.fanResume, disabled: busy || Boolean(state.system_fan_external), onActivate: () => void execute(text.fanResume, resumeFanService, "fan") }) }) : null, fanView === "overview" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(FanPresetRow, { state: state, busy: busy, execute: execute }), SP_JSX.jsx(FanReadings, { state: state, showCurves: true })] }) : SP_JSX.jsxs("section", { className: "bc250-compact-section", children: [SP_JSX.jsx(SectionTitle, { title: text.fanManualControl }), SP_JSX.jsx(Choice, { label: text.fanPwmChannel, value: String(fanChannel), disabled: busy || !detectedFans.length, options: detectedFans.map((channel) => {
                                                const option = state.fan_channel_options?.find((item) => item.channel === channel);
                                                return { key: String(channel), label: `${state.fan_channel_labels?.[String(channel)] || fanTitle(channel, option)}${option?.role === "pump" ? ` · ${text.fanPump}` : ""}` };
                                            }), onChange: (key) => {
                                                const channel = Number(key);
                                                const option = state.fan_channel_options?.find((item) => item.channel === channel);
                                                selectionRef.current.fan = channel;
                                                setFanChannel(channel);
                                                dirty.current.fan = false;
                                                setFanDuty(option?.percent ?? 50);
                                            } }), liveFan ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Reading, { label: text.speed, value: liveFan.percent != null ? `${liveFan.percent}%` : "—" }), SP_JSX.jsx(Reading, { label: "RPM", value: liveFan.rpm != null ? String(liveFan.rpm) : "—" })] }) : null, fanChannel === 2 && liveFan && !fanPump && !liveFan.rpm_observed ? SP_JSX.jsx("p", { className: "bc250-note", children: text.fanWiring }) : null, fanPump ? SP_JSX.jsx("p", { className: "bc250-note", style: { color: tokens.colors.amber }, children: text.fanPumpFloor }) : null, SP_JSX.jsx(CompactSlider, { label: text.speed, value: Math.max(fanMin, Math.min(fanMax, fanDuty)), suffix: "%", min: fanMin, max: fanMax, step: fanStep, disabled: busy || !fanDetected || fanWritesBlocked, onChange: (value) => { dirty.current.fan = true; setFanDuty(value); } }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.apply, primary: true, disabled: busy || !fanDetected || fanWritesBlocked, onActivate: () => void execute(`PWM ${fanChannel}`, () => applyFanChannel(fanChannel, Math.max(fanMin, fanDuty)), "fan") }), SP_JSX.jsx(Action, { label: text.fanModeFirmware, disabled: busy || !fanDetected || fanWritesBlocked, onActivate: () => void execute(`PWM ${fanChannel}`, () => applyFanChannel(fanChannel, "automatic"), "fan") })] }), state.system_fan_policy ? SP_JSX.jsx("p", { className: "bc250-note", children: text.fanServiceDrives }) : null] })] }) : null] }) })] });
}
// Decky's system-fan presets, named and tuned from the desktop's Fans page
// when the player exported them there. They never touch the pump channel.
function FanPresetRow({ state, busy, execute }) {
    const presets = state.fan_profiles?.length ? state.fan_profiles : [
        { key: "quiet", name: "", percent: 40 }, { key: "balanced", name: "", percent: 60 }, { key: "boost", name: "", percent: 80 },
    ];
    const available = (state.system_fan_channels ?? []).length > 0;
    const options = [...presets.map((preset) => ({ key: preset.key, label: presetLabel(preset.key, presets), detail: `${preset.percent}%` })), { key: "automatic", label: text.automatic, detail: "BIOS" }];
    const active = state.system_fan_policy && !state.system_fan_override
        ? null : state.system_fan_preset ?? null;
    const [requested, setRequested] = SP_REACT.useState(null);
    const option = options.find(({ key }) => key === requested);
    const blocked = busy || !available || Boolean(state.system_fan_external) || state.system_fan_override_source === "desktop";
    return SP_JSX.jsxs("section", { className: "bc250-compact-section", children: [SP_JSX.jsx(SectionTitle, { title: text.fanLivePresets }), SP_JSX.jsx(Choice, { label: presets.some((profile) => profile.shared) ? text.fanDesktopPresets : text.fanPresets, disabled: blocked, value: requested ?? active, options: options.map((entry) => ({ key: entry.key, label: `${entry.label} · ${entry.detail}` })), onChange: setRequested }), option ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx("p", { className: "bc250-note", children: text.fanPresetsHint }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.cancel, disabled: busy, onActivate: () => setRequested(null) }), SP_JSX.jsx(Action, { label: text.apply, primary: true, disabled: blocked, onActivate: () => {
                                    setRequested(null);
                                    void execute(`${text.fans} · ${option.label}`, () => applySystemFanPreset(option.key), "fan");
                                } })] })] }) : null, presets.some((profile) => profile.desktop_percent != null && profile.desktop_percent < profile.percent)
                ? SP_JSX.jsx("p", { className: "bc250-note", children: text.fanSharedFloor }) : null] });
}
// The running game's own GPU profile and fan preset. Saved choices are names
// the panel already offers; Decky applies them when the game starts and puts
// the previous ones back when it ends, whether or not this panel is open.
function GameProfiles({ state, busy, registerBack }) {
    const game = useRunningGame();
    const [store, setStore] = SP_REACT.useState({});
    const [view, setView] = SP_REACT.useState(() => game ? "current" : "saved");
    const [editTarget, setEditTarget] = SP_REACT.useState(null);
    const [returnToGame, setReturnToGame] = SP_REACT.useState(null);
    const [removeTarget, setRemoveTarget] = SP_REACT.useState(null);
    const [browseLibrary, setBrowseLibrary] = SP_REACT.useState(false);
    const [showDetails, setShowDetails] = SP_REACT.useState(false);
    const [showMastagDetails, setShowMastagDetails] = SP_REACT.useState(false);
    const [presets, setPresets] = SP_REACT.useState(null);
    const [presetsError, setPresetsError] = SP_REACT.useState("");
    const [presetsLoading, setPresetsLoading] = SP_REACT.useState(false);
    const presetRequest = SP_REACT.useRef(0);
    const [browsedGame, setBrowsedGame] = SP_REACT.useState(null);
    const [variantIndex, setVariantIndex] = SP_REACT.useState(0);
    const [mastagMode, setMastagMode] = SP_REACT.useState("automatic");
    const [working, setWorking] = SP_REACT.useState(false);
    const workingRef = SP_REACT.useRef(false);
    const [draftGpu, setDraftGpu] = SP_REACT.useState(null);
    const [draftFan, setDraftFan] = SP_REACT.useState(null);
    const targetGame = browseLibrary ? browsedGame : game;
    const currentCatalogApp = SP_REACT.useRef(null);
    currentCatalogApp.current = view === "community" ? targetGame?.appId ?? "" : null;
    const load = SP_REACT.useCallback(async () => {
        try {
            const result = await getGameProfiles();
            if (result.ok !== false)
                setStore(result);
        }
        catch { /* retried on the next change */ }
    }, []);
    const loadPresets = SP_REACT.useCallback(async (refresh = false) => {
        if ((targetGame?.appId ?? "") !== currentCatalogApp.current)
            return;
        const request = ++presetRequest.current;
        const subject = targetGame;
        setPresetsLoading(true);
        setPresetsError("");
        try {
            const result = await getCommunityPresets(subject?.appId ?? "", subject?.name ?? "", refresh);
            if (request !== presetRequest.current)
                return;
            if (result.ok !== false) {
                const saved = subject?.appId ? await presetStatus(communityTransaction, subject.appId).catch(() => null) : null;
                if (request !== presetRequest.current)
                    return;
                const current = { ...saved?.current, pending: Boolean(saved?.pending) };
                setPresets({ ...result, current });
                setMastagMode(current.mastag_mode || "automatic");
                const savedVar = current.variant_index;
                const maxVar = (result.community?.length ?? 1) - 1;
                setVariantIndex(typeof savedVar === "number" && savedVar >= 0 && savedVar <= maxVar ? savedVar : 0);
                if (refresh) {
                    if (result.refresh_failed?.length) {
                        toaster.toast({
                            title: text.communityPresets,
                            body: text.communityPresetsPartial.replace("{sources}", result.refresh_failed.join(", ")),
                        });
                    }
                    else {
                        toaster.toast({ title: text.communityPresets, body: text.communityPresetsUpdated });
                    }
                }
            }
            else {
                const message = failureLine(result);
                setPresetsError(message);
                if (refresh)
                    toaster.toast({ title: text.communityPresets, body: message });
            }
        }
        catch (error) {
            if (request === presetRequest.current) {
                const message = failureLine(failed(error));
                setPresetsError(message);
                if (refresh)
                    toaster.toast({ title: text.communityPresets, body: message });
            }
        }
        finally {
            if (request === presetRequest.current)
                setPresetsLoading(false);
        }
    }, [targetGame]);
    SP_REACT.useEffect(() => { void load(); gameStoreListeners.add(load); return () => { gameStoreListeners.delete(load); }; }, [load]);
    SP_REACT.useEffect(() => {
        if (view !== "community")
            return;
        setPresets(null);
        setShowDetails(false);
        setShowMastagDetails(false);
        void loadPresets(false);
        return () => { ++presetRequest.current; };
    }, [view, loadPresets]);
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
    const beginEdit = (target, profile) => {
        setDraftGpu(profile?.gpu ?? null);
        setDraftFan(profile?.fan ?? null);
        setRemoveTarget(null);
        setReturnToGame(null);
        setEditTarget(target);
    };
    const closeEditor = () => {
        setReturnToGame(editTarget?.appId ?? null);
        setEditTarget(null);
        setRemoveTarget(null);
    };
    const save = () => {
        if (!editTarget)
            return;
        const { appId, name } = editTarget;
        void run(async () => {
            const result = await saveGameProfile(appId, name, draftGpu, draftFan);
            if (result.ok === false)
                return result;
            closeEditor();
            if (result.enabled !== false && runningGame?.appId === appId)
                await onGameStart(appId, name, true);
            return result;
        });
    };
    const remove = (appId) => void run(async () => {
        const result = await removeGameProfile(appId);
        if (result.ok === false)
            return result;
        if (result.session?.app_id === appId)
            await restoreGameProfile(appId);
        setEditTarget(null);
        setRemoveTarget(null);
        return result;
    });
    const toggle = (next) => void run(async () => {
        const result = await setGameProfilesEnabled(next);
        if (result.ok === false)
            return result;
        if (!next && result.session)
            await restoreGameProfile(result.session.app_id);
        if (next && game && game.appId === runningGame?.appId)
            await onGameStart(game.appId, game.name);
        return result;
    });
    const profileSummary = (entry) => `GPU: ${gpuLabel(entry.gpu, gpuProfiles)} · ${text.fans}: ${presetLabel(entry.fan, fanPresets)}`;
    const modifyCommunityPreset = async (build, wanted, choice, success, restore = false) => {
        if (!targetGame || workingRef.current)
            return;
        workingRef.current = true;
        setPresetsLoading(true);
        try {
            await changeSteamPreset(communityTransaction, targetGame.appId, build, wanted, choice, restore);
            toaster.toast({ title: text.communityPresets, body: success });
        }
        catch (error) {
            toaster.toast({ title: text.communityPresets, body: failureLine(failed(error)) });
        }
        finally {
            workingRef.current = false;
            await loadPresets(false);
        }
    };
    const applyMastagMode = (mode) => modifyCommunityPreset((before) => ({ launch_options: composeDeckyLaunchOptions(before.launch_options, { mastagMode: mode }) }), { launch_options: "" }, { mastag_mode: mode }, text.communityAppliedLaunch);
    const applyGraphics = (field, value) => modifyCommunityPreset((before) => ({ launch_options: mastagGraphicsOption(before.launch_options, field, value) }), { launch_options: "" }, { [field]: value }, text.communityAppliedLaunch);
    const applyFullVariant = (entry, idx) => modifyCommunityPreset((before) => ({
        ...(entry.launch_options ? { launch_options: (() => {
                let options = composeDeckyLaunchOptions(before.launch_options, { communityLaunch: entry.launch_options });
                const scaler = presets?.current?.scaler;
                const generation = presets?.current?.frame_generation;
                if (scaler && scaler !== "automatic")
                    options = mastagGraphicsOption(options, "scaler", scaler);
                if (generation && generation !== "automatic" && !(generation === "true" && scaler === "0")) {
                    options = mastagGraphicsOption(options, "frame_generation", generation);
                }
                return options;
            })() } : {}),
        ...(entry.compat_tool ? { compat_tool: entry.compat_tool } : {}),
    }), {
        ...(entry.launch_options ? { launch_options: "" } : {}),
        ...(entry.compat_tool ? { compat_tool: "" } : {}),
    }, { variant_index: idx, applied_variant: entry.label || "Recommended", radv: entry.radv ?? null }, text.communityAppliedAll.replace("{game}", targetGame?.name || ""));
    const resetCommunityOverrides = () => modifyCommunityPreset(() => ({}), {}, {}, text.communityRestored, true);
    const communityEntries = presets?.community ?? [];
    const installedMatches = presets?.installed_matches ?? [];
    const activeVariant = communityEntries[variantIndex] ?? communityEntries[0] ?? null;
    const gpuOptions = [{ key: "none", label: text.unchanged }, ...gpuProfiles.map((profile) => ({ key: profile.key, label: gpuProfileName(profile) }))];
    const fanOptions = [{ key: "none", label: text.unchanged }, ...["quiet", "balanced", "boost", "automatic"].map((key) => ({ key, label: presetLabel(key, fanPresets) }))];
    const editProfile = editTarget ? games.find((entry) => entry.app_id === editTarget.appId) : undefined;
    const editor = editTarget ? SP_JSX.jsxs("section", { className: "bc250-profile-editor", children: [SP_JSX.jsx(SectionTitle, { title: editTarget.name }), SP_JSX.jsx(Choice, { label: "GPU", focusOnMount: true, disabled: working, value: draftGpu ?? "none", onChange: (key) => setDraftGpu(key === "none" ? null : key), options: gpuOptions }), SP_JSX.jsx(Choice, { label: text.fans, disabled: working, value: draftFan ?? "none", onChange: (key) => setDraftFan(key === "none" ? null : key), options: fanOptions }), SP_JSX.jsxs(ActionRow, { marginBottom: 6, children: [SP_JSX.jsx(Action, { label: text.cancel, disabled: working, onActivate: closeEditor }), SP_JSX.jsx(Action, { label: text.gameProfileSave, primary: true, disabled: working || (!draftGpu && !draftFan)
                            || Boolean(editProfile && editProfile.gpu === draftGpu && editProfile.fan === draftFan), onActivate: save })] }), editProfile && !removeTarget ? SP_JSX.jsx(ListButton, { label: text.removeGame, disabled: working, onActivate: () => setRemoveTarget(editTarget) }) : null] }) : null;
    const changeView = (next) => {
        setEditTarget(null);
        setRemoveTarget(null);
        setReturnToGame(null);
        setView(next);
    };
    const openCatalog = SP_REACT.useCallback((library, selected = null) => {
        setPresets(null);
        setBrowseLibrary(library);
        setBrowsedGame(selected);
    }, []);
    SP_REACT.useEffect(() => {
        if (!registerBack)
            return;
        registerBack(() => {
            if (removeTarget) {
                setRemoveTarget(null);
                return true;
            }
            if (editTarget) {
                closeEditor();
                return true;
            }
            if (view === "community" && targetGame) {
                if (presetsLoading)
                    return true;
                openCatalog(true);
                return true;
            }
            return false;
        });
        return () => registerBack(null);
    }, [registerBack, removeTarget, editTarget, closeEditor, view, targetGame, presetsLoading, openCatalog]);
    return SP_JSX.jsxs("section", { children: [SP_JSX.jsx(SectionTitle, { title: text.perGameProfiles }), SP_JSX.jsx(SectionTabs, { label: text.perGameProfiles, value: view, onChange: changeView, items: [
                    { key: "current", label: text.gameCurrent, icon: SP_JSX.jsx(LuGamepad2, {}) },
                    { key: "saved", label: text.gameSavedShort, icon: SP_JSX.jsx(LuLibrary, {}) },
                    { key: "community", label: text.gameCommunity, icon: SP_JSX.jsx(LuSlidersHorizontal, {}) },
                ] }), view === "current" ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(SwitchRow, { label: text.applyAutomatically, checked: enabled, disabled: working, onChange: toggle }), editor || (game ? SP_JSX.jsxs("section", { children: [SP_JSX.jsx(SectionTitle, { title: game.name, trailing: active ? SP_JSX.jsx("small", { children: text.gameProfileActive }) : undefined }), saved ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Reading, { label: "GPU", value: gpuLabel(saved.gpu, gpuProfiles) }), SP_JSX.jsx(Reading, { label: text.fans, value: presetLabel(saved.fan, fanPresets) })] }) : SP_JSX.jsx("p", { className: "bc250-note", children: text.gameNoProfile }), SP_JSX.jsx("div", { className: "bc250-profile-actions", children: SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: saved ? text.editProfile : text.assignProfile, primary: true, disabled: working || busy, focusOnMount: returnToGame === game.appId, onActivate: () => beginEdit(game, saved) }) }) })] }) : SP_JSX.jsx("p", { className: "bc250-note", children: text.gameNotRunning }))] }) : null, view === "saved" ? (editor || SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", children: games.length ? [...games].sort((a, b) => a.name.localeCompare(b.name)).map((entry) => {
                    const name = entry.name || appName(Number(entry.app_id));
                    return SP_JSX.jsx(ListButton, { label: name, detail: profileSummary(entry), icon: SP_JSX.jsx(LuGamepad2, {}), value: store.session?.app_id === entry.app_id ? text.gameProfileActive : undefined, disabled: working, focusOnMount: returnToGame === entry.app_id, onActivate: () => beginEdit({ appId: entry.app_id, name }, entry) }, entry.app_id);
                }) : SP_JSX.jsx("p", { className: "bc250-note", children: text.gamesEmpty }) })) : null, removeTarget ? SP_JSX.jsx(InlineConfirm, { message: removeTarget.name, confirmLabel: text.removeGame, danger: true, disabled: working, confirm: () => remove(removeTarget.appId), cancel: () => setRemoveTarget(null) }) : null, view === "community" ? SP_JSX.jsxs("section", { children: [targetGame ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(SectionTitle, { title: targetGame.name }), SP_JSX.jsx(ListButton, { className: "bc250-disclosure-button", label: text.communityBackToList, icon: SP_JSX.jsx(LuArrowLeft, {}), disabled: presetsLoading, onActivate: () => openCatalog(true) }), SP_JSX.jsx(ListButton, { label: games.some((entry) => entry.app_id === targetGame.appId) ? text.editProfile : text.assignProfile, icon: SP_JSX.jsx(LuSlidersHorizontal, {}), disabled: busy || working || presetsLoading, onActivate: () => {
                                    setView("saved");
                                    beginEdit(targetGame, games.find((entry) => entry.app_id === targetGame.appId));
                                } })] }) : game ? SP_JSX.jsx(ListButton, { label: game.name, icon: SP_JSX.jsx(LuGamepad2, {}), disabled: presetsLoading, onActivate: () => openCatalog(false) }) : null, !presets?.loaded ? (SP_JSX.jsx("p", { className: "bc250-note", role: presetsError ? "alert" : "status", style: presetsError ? { color: tokens.colors.red } : undefined, children: presetsLoading ? text.communityPresetsRefreshing : presetsError || text.communityPresetsNotLoaded })) : !targetGame ? (SP_JSX.jsxs("div", { style: { marginBottom: 6 }, children: [SP_JSX.jsxs("div", { style: { color: tokens.colors.muted, fontSize: 13, fontWeight: 700, marginBottom: 5 }, children: [text.communitySelectInstalled, " (", installedMatches.length, ")"] }), !installedMatches.length ? (SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.35 }, children: text.communityNoCompatibleInstalled })) : (SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", children: installedMatches.map((item) => {
                                    const tags = [
                                        item.mastag ? "MastaG" : "",
                                        item.community_count ? (item.applied_variant ? `✓ ${item.applied_variant}` : "BC-250 Fix") : "",
                                    ].filter(Boolean).join(" · ");
                                    return SP_JSX.jsx(ListButton, { label: item.name, detail: tags, disabled: presetsLoading, icon: SP_JSX.jsx(LuGamepad2, {}), onActivate: () => openCatalog(true, { appId: item.app_id, name: item.name }) }, item.app_id);
                                }) }))] })) : SP_JSX.jsxs(SP_JSX.Fragment, { children: [targetGame && hasLaunchCoachOptions(presets) ? (SP_JSX.jsx(ActionRow, { marginBottom: 6, children: SP_JSX.jsx(Action, { label: text.launchCoach, disabled: working || presetsLoading, onActivate: () => {
                                        void activeAccount().then((account) => openLaunchCoach(targetGame, presets, account)).catch((failure) => toaster.toast({ title: text.launchCoach, body: failureLine(failed(failure)) }));
                                    } }) })) : null, !presets.found ? (SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.4, marginBottom: 6 }, children: text.communityPresetsEmpty })) : SP_JSX.jsxs(SP_JSX.Fragment, { children: [presets.graphics_supported || presets.mastag ? SP_JSX.jsxs("div", { style: { borderBottom: communityEntries.length ? `1px solid ${tokens.colors.border_soft}` : "none", marginBottom: 6, paddingBottom: 6 }, children: [SP_JSX.jsx(SectionTitle, { title: text.communityMastagTitle, trailing: presets.mastag_details?.compat ? SP_JSX.jsx("small", { children: presets.mastag_details.compat }) : undefined }), SP_JSX.jsx("p", { className: "bc250-note", children: text.communityMastagHint }), presets.mastag ? SP_JSX.jsx(Choice, { label: text.mode, disabled: working || presetsLoading, value: mastagMode, onChange: (m) => void applyMastagMode(m), options: [
                                                    { key: "automatic", label: text.communityModeAuto },
                                                    { key: "matching", label: text.communityModeMatching },
                                                    { key: "everything", label: text.communityModeAll },
                                                    { key: "off", label: text.communityModeOff },
                                                ] }) : null, SP_JSX.jsx(Choice, { label: text.communityUpscaler, options: [
                                                    { key: "automatic", label: text.communityModeAuto },
                                                    { key: "0", label: text.communityModeOff },
                                                    { key: "freefg-all", label: text.communityOverlayChoice },
                                                    { key: "freefg-hlxfsr4", label: "HLX FSR 4" },
                                                    { key: "freefg-hlxfsr4full", label: "HLX FSR 4 Full" },
                                                    { key: "freefg", label: "FSR 4 RC12" },
                                                    { key: "freefg-hlxdlss", label: "HLX DLSS Model E" },
                                                    { key: "freefg-hlxdlssk", label: "HLX DLSS Preset K" },
                                                ], value: presets.current?.scaler || "automatic", disabled: working || presetsLoading, onChange: (value) => void applyGraphics("scaler", value) }), SP_JSX.jsx(Choice, { label: text.communityFrameGen, options: [
                                                    { key: "automatic", label: text.communityModeAuto },
                                                    { key: "true", label: text.communityFrameGenOn },
                                                    { key: "false", label: text.communityModeOff },
                                                ], value: presets.current?.frame_generation || "automatic", disabled: working || presetsLoading, onChange: (value) => void applyGraphics("frame_generation", value) }), presets.mastag_details && (presets.mastag_details.fg_advice?.length
                                                || presets.mastag_details.proxy?.length || presets.mastag_details.settings_detail?.length) ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DisclosureRow, { label: text.details, open: showMastagDetails, onActivate: () => setShowMastagDetails(!showMastagDetails) }), showMastagDetails ? SP_JSX.jsxs(Drawer, { children: [presets.mastag_details?.fg_advice?.map((fg, i) => (SP_JSX.jsxs("div", { style: { color: tokens.colors.text, fontSize: 13, marginBottom: 3 }, children: [text.communityFrameGen, ": ", SP_JSX.jsx("strong", { children: fg.input || "FG" }), " (", fg.advice, fg.upscaler_input ? ` · ${fg.upscaler_input}` : "", ")"] }, i))), presets.mastag_details?.proxy?.length ? (SP_JSX.jsxs("div", { style: { color: tokens.colors.subtle, fontSize: 13, marginBottom: 3 }, children: ["DLL: ", presets.mastag_details.proxy.join(", ")] })) : null, presets.mastag_details?.settings_detail?.length ? (SP_JSX.jsx("div", { style: { color: tokens.colors.muted, fontFamily: "monospace", fontSize: 13, marginBottom: 5, padding: "3px 5px" }, children: presets.mastag_details.settings_detail.slice(0, 5).map((s) => `${s.key}=${s.value}`).join(" · ") })) : null] }) : null] }) : null] }) : null, communityEntries.length > 1 ? (SP_JSX.jsx("div", { style: { marginBottom: 5 }, children: SP_JSX.jsx(Choice, { disabled: working || presetsLoading, label: text.communityPresets, value: String(variantIndex), onChange: (k) => setVariantIndex(Number(k)), options: communityEntries.map((e, idx) => ({ key: String(idx), label: e.label || `#${idx + 1}` })) }) })) : null, activeVariant ? (() => {
                                        const tool = activeVariant.proton || activeVariant.compat_tool || "";
                                        const reqParts = [];
                                        if (activeVariant.requires?.uma_min_mb)
                                            reqParts.push(`UMA ≥ ${activeVariant.requires.uma_min_mb} MB`);
                                        if (activeVariant.requires?.gttsize)
                                            reqParts.push(`GTT ${activeVariant.requires.gttsize}`);
                                        const radvOpts = activeVariant.radv?.options
                                            ? Object.entries(activeVariant.radv.options).map(([k, v]) => `${k}=${String(v)}`).join(", ")
                                            : "";
                                        return SP_JSX.jsxs("div", { className: "bc250-compact-section", children: [SP_JSX.jsx(SectionTitle, { title: activeVariant.label || "BC-250 Fix", trailing: activeVariant.stability ? SP_JSX.jsx("small", { children: activeVariant.stability }) : undefined }), tool ? SP_JSX.jsxs("div", { style: { color: tokens.colors.text, fontSize: 13, marginBottom: 2 }, children: ["Proton: ", SP_JSX.jsx("strong", { children: tool }), activeVariant.proton_branch ? ` [${activeVariant.proton_branch}]` : ""] }) : null, activeVariant.proton_note ? SP_JSX.jsx("div", { style: { color: tokens.colors.orange, fontSize: 13, lineHeight: 1.3, marginBottom: 3 }, children: activeVariant.proton_note }) : null, reqParts.length ? SP_JSX.jsx("div", { style: { color: tokens.colors.orange, fontSize: 13, fontWeight: 650, marginBottom: 2 }, children: reqParts.join(" · ") }) : null, activeVariant.requires?.note ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.3, marginBottom: 3 }, children: activeVariant.requires.note }) : null, presets.current?.radv ? SP_JSX.jsxs("div", { style: { color: tokens.colors.green, fontSize: 13, fontWeight: 700, marginBottom: 3 }, children: ["\u2713 ", text.communityAppliedRadv] }) : null, activeVariant.notes ? SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.35, marginBottom: 4 }, children: activeVariant.notes }) : null, activeVariant.launch_options || radvOpts ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DisclosureRow, { label: text.details, open: showDetails, onActivate: () => setShowDetails(!showDetails) }), showDetails ? SP_JSX.jsx("pre", { className: "bc250-game-details", children: [activeVariant.launch_options,
                                                                radvOpts ? `RADV (${activeVariant.radv?.match}): ${radvOpts}` : ""].filter(Boolean).join("\n") }) : null] }) : null, SP_JSX.jsxs(ActionRow, { marginBottom: 2, children: [SP_JSX.jsx(Action, { label: text.communityApplyAll, primary: true, disabled: working || presetsLoading, onActivate: () => void applyFullVariant(activeVariant, variantIndex) }), activeVariant.compat_tool ? SP_JSX.jsx(Action, { label: text.communityApplyProton, disabled: working || presetsLoading, onActivate: () => {
                                                                const tool = activeVariant.compat_tool;
                                                                void modifyCommunityPreset(() => ({ compat_tool: tool }), { compat_tool: "" }, {}, text.communityAppliedProton.replace("{tool}", tool));
                                                            } }) : null] })] });
                                    })() : null] }), (presets.current?.backup || presets.current?.radv || presets.current?.pending) ? (SP_JSX.jsx(ActionRow, { marginBottom: 4, children: SP_JSX.jsx(Action, { label: text.communityRestore, danger: true, disabled: working || presetsLoading, onActivate: () => void resetCommunityOverrides() }) })) : null] }), SP_JSX.jsx(ActionRow, { marginBottom: 0, children: SP_JSX.jsx(Action, { label: presetsLoading ? text.communityPresetsRefreshing : text.communityPresetsRefresh, disabled: presetsLoading, onActivate: () => void loadPresets(true) }) })] }) : null] });
}
function SleepTab() {
    const [sleep, setSleep] = SP_REACT.useState(null);
    const [working, setWorking] = SP_REACT.useState(false);
    const workingRef = SP_REACT.useRef(false);
    const mountedRef = SP_REACT.useRef(true);
    const [openDrawer, setOpenDrawer] = SP_REACT.useState(null);
    SP_REACT.useEffect(() => {
        mountedRef.current = true;
        return () => { mountedRef.current = false; };
    }, []);
    const request = SP_REACT.useRef(0);
    const checking = SP_REACT.useRef(false);
    const load = SP_REACT.useCallback(async () => {
        const id = ++request.current;
        checking.current = true;
        try {
            const next = await withTimeout(getSleepStatus(), STATUS_TIMEOUT_MS);
            if (mountedRef.current && id === request.current)
                setSleep(next);
        }
        catch (error) {
            if (mountedRef.current && id === request.current) {
                setSleep({ available: false, installed: false, error: failureLine(failed(error)), problems: [] });
            }
        }
        finally {
            if (id === request.current)
                checking.current = false;
        }
    }, []);
    SP_REACT.useEffect(() => {
        void load();
        const timer = globalThis.setInterval(() => {
            if (!workingRef.current && !checking.current)
                void load();
        }, 5000);
        return () => {
            globalThis.clearInterval(timer);
            request.current++;
        };
    }, [load]);
    SP_REACT.useEffect(() => setOpenDrawer(null), [sleep?.provider]);
    const act = async (title, op) => {
        if (workingRef.current)
            return;
        request.current++;
        workingRef.current = true;
        setWorking(true);
        try {
            const res = await op();
            toaster.toast({ title, body: res.ok === false ? failureLine(res) : text.success });
        }
        catch (error) {
            toaster.toast({ title, body: failureLine(failed(error)) });
        }
        finally {
            workingRef.current = false;
            if (mountedRef.current)
                setWorking(false);
            await load();
        }
    };
    const confirmAction = (title, op) => {
        DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: title, strDescription: "movacx/bc250-native-sleep", strOKButtonText: title, onOK: () => void act(title, op) }));
    };
    if (!sleep) {
        return SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: text.sleepTab }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, padding: "6px 2px" }, children: text.sleepLoading })] });
    }
    if (sleep.error) {
        return SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: text.sleepTab }), SP_JSX.jsx("p", { className: "bc250-note", role: "alert", style: { color: tokens.colors.red }, children: sleep.error }), SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.sleepRefresh, disabled: working, onActivate: () => void load() }) })] });
    }
    if (!sleep.available || !sleep.installed) {
        return SP_JSX.jsxs("section", { style: { marginBottom: 12 }, children: [SP_JSX.jsx(SectionTitle, { title: text.sleepTab }), SP_JSX.jsxs("div", { style: { padding: "10px 10px" }, children: [SP_JSX.jsx("div", { style: { color: tokens.colors.text, fontSize: 13, fontWeight: 650, marginBottom: 4 }, children: text.sleepNotInstalled }), SP_JSX.jsx("div", { style: { color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.4 }, children: text.sleepInstallHint }), SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.sleepRefresh, disabled: working, onActivate: () => void load() }) })] })] });
    }
    if (sleep.provider === "superkeka") {
        const modes = [
            ...(sleep.s3_ready ? [{ key: "s3", label: text.sleepModeS3 }] : []),
            ...(sleep.hibernate_ready ? [{ key: "hibernate", label: text.sleepModeS4 }] : []),
        ];
        return SP_JSX.jsxs("section", { style: { marginBottom: 8 }, children: [SP_JSX.jsx(SectionTitle, { title: "superkeka/bc250-sleep" }), SP_JSX.jsx(StatusRow, { label: "ACPI S3", value: sleep.s3_ready ? text.sleepReady : text.sleepOff, active: Boolean(sleep.s3_ready) }), SP_JSX.jsx(StatusRow, { label: text.sleepHibernateStatus, value: sleep.hibernate_ready ? text.sleepReady : text.sleepOff, active: Boolean(sleep.hibernate_ready) }), modes.length > 0 && SP_JSX.jsx(Choice, { label: text.sleepMode, value: sleep.mode ?? "s3", disabled: working, options: modes, onChange: (next) => void act(text.sleepTab, () => setSleepMode(next)) }), SP_JSX.jsx(Choice, { label: text.sleepPowerOff, value: sleep.shutdown_mode ?? "default", disabled: working, options: [{ key: "default", label: text.sleepShutdownDefault }, { key: "wake", label: text.sleepShutdownWake }], onChange: (next) => void act(text.sleepPowerOff, () => setSleepShutdownMode(next)) }), SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.sleepRefresh, disabled: working, onActivate: () => void load() }) })] });
    }
    const mode = sleep.mode ?? "s3";
    const shutdownMode = sleep.shutdown_mode ?? "default";
    const diskMode = sleep.hibernate_disk_mode ?? "platform";
    const problems = sleep.problems ?? [];
    const powerSummary = `${shutdownMode === "wake" ? text.sleepShutdownWake : text.sleepShutdownDefault} · ${diskMode === "shutdown" ? text.sleepDiskShutdown : text.sleepDiskPlatform}`;
    const statusSummary = problems.length ? `${problems.length}` : sleep.s3_ready ? text.sleepReady : text.sleepOff;
    const statusTone = sleep.pause_active ? tokens.colors.amber : sleep.s3_ready ? tokens.colors.green : tokens.colors.red;
    const headerStatus = sleep.pause_active ? text.sleepModePause : sleep.bios ? `BIOS ${sleep.bios}` : statusSummary;
    return SP_JSX.jsxs("section", { style: { marginBottom: 8 }, children: [SP_JSX.jsx(SectionTitle, { title: "movacx/bc250-native-sleep", trailing: SP_JSX.jsx("small", { style: { color: statusTone }, children: headerStatus }) }), SP_JSX.jsx(Choice, { label: text.sleepMode, value: mode, disabled: working, options: [
                    { key: "s3", label: `${text.sleepModeS3} · ACPI` },
                    { key: "hibernate", label: `${text.sleepModeS4} · ${text.sleepDiskStorage}` },
                    { key: "pause", label: `${text.sleepModePause} · ${sleep.unlocked_8_cores ? text.sleepEightCores : text.sleepInstant}` },
                ], onChange: (next) => void act(text.sleepTab, () => setSleepMode(next)) }), mode === "s3" && sleep.unlocked_8_cores ? (SP_JSX.jsx("p", { className: "bc250-note", style: { color: tokens.colors.amber, marginTop: 6 }, children: text.sleepUnlockedWarn })) : null, SP_JSX.jsx(SectionTitle, { title: text.sleepActions }), SP_JSX.jsxs(ActionRow, { marginBottom: 6, children: [SP_JSX.jsx(Action, { label: sleep.pause_active ? text.sleepResumeNow : text.sleepNow, primary: true, disabled: working, onActivate: () => confirmAction(sleep.pause_active ? text.sleepResumeNow : text.sleepNow, sleep.pause_active ? triggerWake : triggerSleep) }), SP_JSX.jsx(Action, { label: sleep.pause_active ? text.sleepNow : text.sleepPauseNow, disabled: working, onActivate: () => confirmAction(sleep.pause_active ? text.sleepNow : text.sleepPauseNow, sleep.pause_active ? triggerSleep : triggerPause) }), SP_JSX.jsx(Action, { label: text.sleepHibernateNow, fullWidth: true, disabled: working || !sleep.hibernate_ready, onActivate: () => confirmAction(text.sleepHibernateNow, triggerHibernate) })] }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: openDrawer === "power" ? (event) => { event.preventDefault(); event.stopPropagation(); setOpenDrawer(null); } : undefined, children: [SP_JSX.jsx(DisclosureRow, { label: text.sleepPowerOff, value: powerSummary, open: openDrawer === "power", onActivate: () => setOpenDrawer(openDrawer === "power" ? null : "power") }), openDrawer === "power" ? (SP_JSX.jsxs(Drawer, { children: [SP_JSX.jsx(Choice, { label: "S5", disabled: working, value: shutdownMode, onChange: (next) => { if (next !== shutdownMode)
                                    void act(text.sleepPowerOff, () => setSleepShutdownMode(next)); }, options: [
                                    { key: "default", label: text.sleepShutdownDefault },
                                    { key: "wake", label: text.sleepShutdownWake },
                                ] }), SP_JSX.jsx(Choice, { label: text.sleepHibernateDisk, disabled: working, value: diskMode, onChange: (next) => { if (next !== diskMode)
                                    void act(text.sleepHibernateDisk, () => setSleepHibernateMode(next)); }, options: [
                                    { key: "platform", label: text.sleepDiskPlatform },
                                    { key: "shutdown", label: text.sleepDiskShutdown },
                                ] })] })) : null] }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "down", onCancel: openDrawer === "status" ? (event) => { event.preventDefault(); event.stopPropagation(); setOpenDrawer(null); } : undefined, children: [SP_JSX.jsx(DisclosureRow, { label: text.sleepStatus, value: statusSummary, warn: problems.length > 0 || !sleep.s3_ready, open: openDrawer === "status", onActivate: () => setOpenDrawer(openDrawer === "status" ? null : "status") }), openDrawer === "status" ? (SP_JSX.jsxs(Drawer, { children: [SP_JSX.jsx(StatusRow, { label: "ACPI S3", value: sleep.s3_ready ? text.sleepReady : text.sleepOff, active: Boolean(sleep.s3_ready) }), SP_JSX.jsx(StatusRow, { label: text.sleepHibernateStatus, value: sleep.hibernate_ready ? text.sleepReady : text.sleepOff, active: Boolean(sleep.hibernate_ready) }), SP_JSX.jsx(StatusRow, { label: text.sleepModule, value: sleep.bc250_pm_loaded ? text.sleepReady : text.sleepOff, active: Boolean(sleep.bc250_pm_loaded) }), SP_JSX.jsx(StatusRow, { label: text.sleepThreads, value: `${sleep.cpu_threads_online || "—"} / ${sleep.cpu_threads_present ?? "—"}`, active: null }), problems.length ? (SP_JSX.jsx("div", { style: { background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.amber}`, borderRadius: 4, color: tokens.colors.amber, fontSize: 13, lineHeight: 1.35, marginTop: 6, padding: "6px 8px" }, children: problems.map((p, idx) => SP_JSX.jsxs("div", { children: ["\u2022 ", p] }, idx)) })) : null] })) : null] })] });
}
function ReportsTab() {
    const [items, setItems] = SP_REACT.useState([]);
    const [loading, setLoading] = SP_REACT.useState(true);
    const [working, setWorking] = SP_REACT.useState(false);
    const [openIndex, setOpenIndex] = SP_REACT.useState(null);
    const [error, setError] = SP_REACT.useState("");
    const mountedRef = SP_REACT.useRef(true);
    const workingRef = SP_REACT.useRef(false);
    const load = SP_REACT.useCallback(async () => {
        setLoading(true);
        try {
            const reply = await withTimeout(getDiagnostics(), STATUS_TIMEOUT_MS);
            if (!mountedRef.current)
                return;
            if (reply.ok === false)
                setError(failureLine(reply));
            else {
                setError("");
                setItems(reply.items ?? []);
            }
        }
        catch (failure) {
            if (mountedRef.current)
                setError(failureLine(failed(failure)));
        }
        finally {
            if (mountedRef.current)
                setLoading(false);
        }
    }, []);
    SP_REACT.useEffect(() => {
        mountedRef.current = true;
        void load();
        return () => { mountedRef.current = false; };
    }, [load]);
    const send = async (index, at = -1) => {
        if (workingRef.current)
            return;
        workingRef.current = true;
        setWorking(true);
        try {
            const reply = await withTimeout(sendDiagnosticReport(index, at), 60_000);
            if (reply.ok === false) {
                // The helper's own sentence, not the generic "could not be verified".
                const reason = reply.error ? String(reply.error).replace(/^(?:ERR\s+)?QUICK_ACCESS_[A-Z0-9_]+:\s*/, "") : failureLine(reply);
                toaster.toast({ title: text.reportsTab, body: reason });
                if (mountedRef.current)
                    setError(reason);
            }
            else {
                if (mountedRef.current)
                    setError("");
                toaster.toast({
                    title: text.reportsTab,
                    body: text.reportsSent.replace("{id}", String(reply.id || "OK")),
                });
            }
        }
        catch (failure) {
            toaster.toast({ title: text.reportsTab, body: failureLine(failed(failure)) });
        }
        finally {
            workingRef.current = false;
            if (mountedRef.current)
                setWorking(false);
        }
    };
    const clear = () => {
        DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: text.reportsClear, strDescription: text.reportsTab, bDestructiveWarning: true, strOKButtonText: text.reportsClear, onOK: () => {
                if (workingRef.current)
                    return;
                workingRef.current = true;
                setWorking(true);
                void clearDiagnostics()
                    .then((reply) => {
                    if (reply.ok === false)
                        toaster.toast({ title: text.reportsTab, body: failureLine(reply) });
                    else if (mountedRef.current) {
                        setItems([]);
                        setOpenIndex(null);
                    }
                })
                    .catch((failure) => toaster.toast({ title: text.reportsTab, body: failureLine(failed(failure)) }))
                    .finally(() => { workingRef.current = false; if (mountedRef.current)
                    setWorking(false); });
            } }));
    };
    return SP_JSX.jsxs("section", { children: [SP_JSX.jsx(SectionTitle, { title: text.reportsTab, trailing: items.length ? SP_JSX.jsx("small", { children: items.length }) : undefined }), error ? SP_JSX.jsx("p", { className: "bc250-note", role: "alert", style: { color: tokens.colors.red }, children: error }) : null, SP_JSX.jsxs(ActionRow, { marginBottom: 6, children: [SP_JSX.jsx(Action, { label: text.reportsSendAll, primary: true, disabled: working || !items.length, onActivate: () => void send(-1) }), SP_JSX.jsx(Action, { label: text.reportsClear, danger: true, disabled: working || !items.length, onActivate: clear })] }), loading ? SP_JSX.jsx("p", { className: "bc250-note", role: "status", children: text.sensorReading })
                : !items.length ? SP_JSX.jsx("p", { className: "bc250-note", children: text.reportsEmpty })
                    : SP_JSX.jsx(DFL.Focusable, { "flow-children": "down", children: items.map((item, index) => {
                            const code = item.code || "BC250-GENERAL-001";
                            const when = typeof item.at === "number" ? new Date(item.at * 1000).toLocaleString() : "";
                            const shortDate = typeof item.at === "number" ? new Date(item.at * 1000).toLocaleDateString() : undefined;
                            return SP_JSX.jsxs(CollapsibleSection, { label: item.module ? `${item.module} · ${code}` : code, value: shortDate, open: openIndex === index, onToggle: () => setOpenIndex(openIndex === index ? null : index), children: [item.target ? SP_JSX.jsx(Reading, { label: text.reportTarget, value: item.target }) : null, when ? SP_JSX.jsx(Reading, { label: text.reportRecorded, value: when }) : null, item.error ? SP_JSX.jsx("p", { className: "bc250-note", style: { whiteSpace: "pre-wrap", overflowWrap: "anywhere" }, children: item.error }) : null, SP_JSX.jsx(ActionRow, { children: SP_JSX.jsx(Action, { label: text.reportsSend, primary: true, disabled: working, onActivate: () => void send(index, item.at ?? -1) }) })] }, `${item.at ?? index}-${index}`);
                        }) })] });
}
const LANGUAGE_CHOICES = [
    { key: "en", label: "English" },
    { key: "es", label: "Español (España)" },
    { key: "es-419", label: "Español (Latinoamérica)" },
    { key: "pt", label: "Português" },
    { key: "ru", label: "Русский" },
    { key: "pl", label: "Polski" },
    { key: "de", label: "Deutsch" },
    { key: "uk", label: "Українська" },
];
const accentLabel = (key) => ({
    blue: text.accentBlue, orange: text.accentOrange, cyan: text.accentCyan,
    white: text.accentWhite, purple: text.accentPurple, green: text.accentGreen,
}[key]);
function SettingsTab({ settings, setSettings }) {
    const [langSetting, setLangSetting] = SP_REACT.useState(() => getQuickAccessLanguageSetting());
    const restoreAppearance = () => setSettings({
        ...settings, accent: DEFAULT_SETTINGS.accent, sensorLayout: DEFAULT_SETTINGS.sensorLayout,
    });
    return SP_JSX.jsxs("section", { className: "bc250-settings", children: [SP_JSX.jsx(SectionTitle, { title: text.settingsTab }), SP_JSX.jsxs("section", { className: "bc250-settings-section", children: [SP_JSX.jsx("h3", { children: text.panelAppearance }), SP_JSX.jsx(Choice, { label: text.language, value: langSetting, options: [{ key: "auto", label: text.automatic }, ...LANGUAGE_CHOICES], onChange: (next) => {
                            const chosen = next;
                            setLangSetting(chosen);
                            setQuickAccessLanguageSetting(chosen);
                        } }), SP_JSX.jsx(Choice, { label: text.accentColor, value: settings.accent, options: ACCENT_KEYS.map((key) => ({ key, label: accentLabel(key), swatch: ACCENT_SWATCHES[key].focus })), onChange: (accent) => setSettings({ ...settings, accent: accent }) }), SP_JSX.jsx(ListButton, { label: text.panelResetAppearance, onActivate: restoreAppearance, disabled: settings.accent === DEFAULT_SETTINGS.accent && settings.sensorLayout === DEFAULT_SETTINGS.sensorLayout })] }), SP_JSX.jsxs("section", { className: "bc250-settings-section", children: [SP_JSX.jsx("h3", { children: text.panelQuick }), SP_JSX.jsx(Choice, { label: text.panelEntryView, value: settings.entryView, options: [
                            { key: "home", label: text.panelHome },
                            { key: "last", label: text.panelLastView },
                            { key: "monitor", label: text.monitoring },
                        ], onChange: (entryView) => setSettings({ ...settings, entryView: entryView }) }), SP_JSX.jsx(SwitchRow, { label: text.launchCoach, description: text.launchCoachHint, checked: settings.launchCoach, onChange: (launchCoach) => setSettings({ ...settings, launchCoach }) })] }), SP_JSX.jsxs("section", { className: "bc250-settings-section", children: [SP_JSX.jsx("h3", { children: text.monitoring }), SP_JSX.jsx(SensorLayoutSelector, { value: settings.sensorLayout, onChange: (sensorLayout) => setSettings({ ...settings, sensorLayout }) }), SP_JSX.jsx(Choice, { label: text.panelDefaultMonitor, value: settings.monitorSection, options: [
                            { key: "cpu", label: "CPU" },
                            { key: "gpu", label: "GPU" },
                            { key: "all", label: text.allSensors },
                        ], onChange: (monitorSection) => setSettings({ ...settings, monitorSection: monitorSection }) }), SP_JSX.jsx(Choice, { label: text.refreshInterval, description: text.refreshIntervalHint, value: String(settings.refreshIntervalMs), options: REFRESH_INTERVAL_OPTIONS.map((ms) => ({ key: String(ms), label: `${ms / 1000} s` })), onChange: (ms) => setSettings({ ...settings, refreshIntervalMs: Number(ms) }) }), SP_JSX.jsx(Choice, { label: text.panelMemoryTimeout, value: String(settings.gddr6Minutes), options: GDDR6_TIMEOUT_OPTIONS.map((minutes) => ({ key: String(minutes), label: `${minutes} min` })), onChange: (minutes) => setSettings({ ...settings, gddr6Minutes: Number(minutes) }) })] })] });
}
const offeredLaunchCoaches = new Set();
let launchCoachEvent = 0;
function LaunchCoach({ game, presets, account, close }) {
    const [scaler, setScaler] = SP_REACT.useState("");
    const [generation, setGeneration] = SP_REACT.useState("");
    const [proton, setProton] = SP_REACT.useState("");
    const [saving, setSaving] = SP_REACT.useState(false);
    const savingRef = SP_REACT.useRef(false);
    const [error, setError] = SP_REACT.useState("");
    const graphics = Boolean(presets.coach_graphics) && (!proton || (presets.coach_mastag ?? []).includes(proton));
    const protonTools = presets.coach_proton ?? [];
    const protonName = (name) => ({
        proton_experimental: "Proton Experimental", proton_hotfix: "Proton Hotfix",
        proton_9: "Proton 9", proton_10: "Proton 10", proton_11: "Proton 11",
    }[name] ?? name);
    const keep = { key: "", label: text.unchanged };
    const save = async () => {
        if (savingRef.current || (!scaler && !generation && !proton))
            return;
        savingRef.current = true;
        setSaving(true);
        setError("");
        try {
            const override = scaler || generation;
            if (override && !(presets.coach_mastag ?? []).includes(proton || await selectedSteamProton(game.appId, account))) {
                setError(text.launchCoachNeedsProton);
                return;
            }
            await changeSteamPreset(communityTransaction, game.appId, (before) => {
                const after = {};
                if (override) {
                    let launch = before.launch_options ?? "";
                    if (scaler)
                        launch = mastagGraphicsOption(launch, "scaler", scaler);
                    if (generation)
                        launch = mastagGraphicsOption(launch, "frame_generation", generation);
                    after.launch_options = launch;
                }
                if (proton)
                    after.compat_tool = proton;
                return after;
            }, {
                ...(override ? { launch_options: "" } : {}),
                ...(proton ? { compat_tool: "" } : {}),
            }, {
                ...(scaler ? { scaler } : {}),
                ...(generation ? { frame_generation: generation } : {}),
            }, false, account);
            toaster.toast({ title: text.launchCoach, body: text.launchCoachNext });
            close();
            notifyGameStore();
        }
        catch (failure) {
            setError(failureLine(failed(failure)));
        }
        finally {
            savingRef.current = false;
            setSaving(false);
        }
    };
    return SP_JSX.jsx(DFL.ModalRoot, { bDisableBackgroundDismiss: saving, onCancel: () => { if (!savingRef.current)
            close(); }, bCancelDisabled: saving, children: SP_JSX.jsxs(DFL.Focusable, { className: "bc250-dialog", "flow-children": "down", style: accentStyle(ACCENT_SWATCHES[loadSettings().accent]), children: [SP_JSX.jsx(PanelStyles, {}), SP_JSX.jsxs("header", { className: "bc250-dialog-header", children: [SP_JSX.jsx("span", { children: text.launchCoach }), DFL.DialogHeader ? SP_JSX.jsx(DFL.DialogHeader, { children: game.name }) : SP_JSX.jsx("h2", { children: game.name })] }), SP_JSX.jsxs(DFL.Focusable, { className: "bc250-dialog-body", "flow-children": "down", children: [SP_JSX.jsx("p", { className: "bc250-note", children: text.launchCoachNext }), protonTools.length ? SP_JSX.jsx(SP_JSX.Fragment, { children: SP_JSX.jsx(Choice, { label: "Proton", value: proton, disabled: saving, onChange: (value) => {
                                    setProton(value);
                                    if (value && !(presets.coach_mastag ?? []).includes(value)) {
                                        setScaler("");
                                        setGeneration("");
                                    }
                                }, options: [keep, ...protonTools.map((name) => ({ key: name, label: protonName(name) }))] }) }) : null, graphics && !proton ? SP_JSX.jsx("p", { className: "bc250-note", children: text.communityMastagHint }) : null, graphics ? SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(Choice, { label: text.communityUpscaler, value: scaler, disabled: saving, onChange: (value) => {
                                        setScaler(value);
                                        if (value === "0" && generation === "true")
                                            setGeneration("");
                                    }, options: [keep, { key: "automatic", label: text.communityModeAuto },
                                        { key: "0", label: text.communityModeOff }, { key: "freefg", label: "FSR 4 RC12" },
                                        { key: "freefg-hlxfsr4", label: "HLX FSR 4" }, { key: "freefg-hlxdlss", label: "HLX DLSS Model E" }] }), SP_JSX.jsx(Choice, { label: text.communityFrameGen, value: generation, disabled: saving, onChange: setGeneration, options: [keep, { key: "automatic", label: text.communityModeAuto },
                                        ...(scaler === "0" ? [] : [{ key: "true", label: text.communityFrameGenOn }]),
                                        { key: "false", label: text.communityModeOff }] })] }) : null, error ? SP_JSX.jsx("p", { className: "bc250-note", role: "alert", children: error }) : null] }), SP_JSX.jsxs(ActionRow, { children: [SP_JSX.jsx(Action, { label: text.cancel, disabled: saving, onActivate: close }), SP_JSX.jsx(Action, { label: text.save, primary: true, disabled: saving || !(scaler || generation || proton), onActivate: () => void save() })] })] }) });
}
function hasLaunchCoachOptions(presets) {
    return presets.ok !== false && Boolean(presets.coach_graphics || presets.coach_proton?.length);
}
function openLaunchCoach(game, presets, account) {
    const modal = DFL.showModal(SP_JSX.jsx(LaunchCoach, { game: game, presets: presets, account: account, close: () => modal.Close() }));
}
async function offerLaunchCoach(appId, name) {
    const event = ++launchCoachEvent;
    if (!loadSettings().launchCoach)
        return;
    try {
        const account = await activeAccount();
        const key = `bc250-quick-access:launch-coach:${account}:${appId}`;
        if (offeredLaunchCoaches.has(key) || globalThis.localStorage?.getItem(key))
            return;
        const presets = await getCommunityPresets(appId, name, false);
        if (!presets.installed_game || !(presets.mastag || presets.community?.length) ||
            !hasLaunchCoachOptions(presets) || await activeAccount() !== account ||
            launchCoachEvent !== event || runningGame?.appId !== appId || !loadSettings().launchCoach)
            return;
        openLaunchCoach({ appId, name }, presets, account);
        offeredLaunchCoaches.add(key);
        try {
            globalThis.localStorage?.setItem(key, "1");
        }
        catch { /* once for this Steam session */ }
    }
    catch { /* Steam is launching the game. The settings remain available from Quick Access. */ }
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
