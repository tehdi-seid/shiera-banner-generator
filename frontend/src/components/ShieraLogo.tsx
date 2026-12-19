export type ShieraLogoVariant =
  | "dark"
  | "light"
  | "mono-light"
  | "mono-dark"
  | "purple"
  | "corbeau";

const BRAND_COLORS = {
  gloomyPurple: "#8763D9",
  corbeau: "#120928",
  plaster: "#EAEAEA",
  white: "#FFFFFF",
  blackWash: "#0C0D0E",
} as const;

// Exact traced geometry from your uploaded logo.
// Original SVG viewBox: 0 0 1921 1921
const MARK_PATH = `
M 775,497 L 744,512 L 718,531 L 504,745 L 494,759 L 484,778
L 478,796 L 475,811 L 475,821 L 474,822 L 475,823 L 475,846
L 478,861 L 485,881 L 491,893 L 499,905 L 507,915 L 534,942
L 539,953 L 539,966 L 535,976 L 511,1000 L 497,1017 L 486,1036
L 479,1055 L 475,1074 L 475,1096 L 474,1097 L 475,1098 L 475,1107
L 476,1108 L 477,1119 L 483,1139 L 489,1152 L 504,1174 L 720,1390
L 742,1406 L 769,1420 L 789,1427 L 812,1432 L 831,1433 L 832,1434
L 864,1433 L 865,1432 L 881,1430 L 908,1422 L 937,1408 L 948,1400
L 959,1397 L 970,1399 L 989,1411 L 1013,1422 L 1040,1430 L 1058,1432
L 1059,1433 L 1087,1434 L 1088,1433 L 1109,1432 L 1135,1426 L 1154,1419
L 1182,1404 L 1202,1389 L 1416,1175 L 1429,1157 L 1436,1143 L 1444,1118
L 1445,1108 L 1446,1107 L 1445,1106 L 1446,1105 L 1446,1094 L 1447,1093
L 1446,1092 L 1447,1091 L 1446,1075 L 1441,1052 L 1437,1041 L 1429,1025
L 1421,1013 L 1386,976 L 1382,967 L 1382,962 L 1381,961 L 1382,960
L 1381,959 L 1383,949 L 1387,942 L 1411,918 L 1426,899 L 1437,878
L 1441,867 L 1446,844 L 1446,813 L 1443,797 L 1438,781 L 1430,764
L 1415,743 L 1204,532 L 1180,514 L 1151,499 L 1127,491 L 1107,487
L 1100,487 L 1099,486 L 1061,486 L 1060,487 L 1059,486 L 1058,487
L 1041,489 L 1019,495 L 1006,500 L 986,510 L 971,520 L 964,522
L 956,522 L 948,519 L 935,510 L 915,500 L 892,492 L 869,487
L 850,486 L 849,485 L 848,486 L 821,486 L 820,487 L 802,489 Z

M 955,564 L 966,564 L 975,568 L 1349,942 L 1352,947 L 1355,958
L 1354,959 L 1355,960 L 1353,970 L 1346,981 L 977,1350 L 970,1354
L 962,1356 L 954,1355 L 944,1350 L 573,979 L 570,975 L 566,963
L 567,962 L 566,957 L 568,949 L 575,938 L 943,570 L 949,566 Z

M 960,691 L 960,705 L 958,714 L 959,715 L 958,716 L 955,738
L 949,761 L 940,786 L 931,804 L 931,806 L 921,824 L 909,842
L 888,868 L 868,888 L 846,906 L 820,923 L 799,934 L 772,945
L 740,954 L 724,957 L 718,957 L 717,958 L 698,959 L 697,960
L 696,959 L 694,960 L 716,961 L 717,962 L 723,962 L 739,965
L 762,971 L 794,983 L 823,998 L 847,1014 L 871,1034 L 886,1049
L 906,1073 L 919,1092 L 940,1133 L 949,1158 L 956,1186 L 958,1204
L 959,1205 L 959,1213 L 960,1214 L 960,1228 L 961,1212 L 962,1211
L 961,1210 L 962,1209 L 962,1203 L 963,1202 L 963,1196 L 966,1180
L 973,1154 L 982,1130 L 991,1111 L 993,1109 L 993,1107 L 1003,1090
L 1017,1070 L 1032,1052 L 1053,1031 L 1066,1020 L 1085,1006 L 1116,988
L 1118,988 L 1136,979 L 1162,970 L 1198,962 L 1205,962 L 1214,960
L 1215,961 L 1216,960 L 1227,960 L 1225,959 L 1224,960 L 1223,959
L 1203,958 L 1172,952 L 1146,944 L 1126,936 L 1106,926 L 1079,909
L 1055,890 L 1030,865 L 1011,841 L 994,814 L 979,782 L 971,759
L 965,735 L 965,730 L 962,717 Z
`;

function getPalette(variant: ShieraLogoVariant) {
  switch (variant) {
    case "light":
      return {
        mark: BRAND_COLORS.gloomyPurple,
        text: BRAND_COLORS.corbeau,
      };

    case "mono-light":
      return {
        mark: BRAND_COLORS.white,
        text: BRAND_COLORS.white,
      };

    case "mono-dark":
      return {
        mark: BRAND_COLORS.blackWash,
        text: BRAND_COLORS.blackWash,
      };

    case "purple":
      return {
        mark: BRAND_COLORS.gloomyPurple,
        text: BRAND_COLORS.gloomyPurple,
      };

    case "corbeau":
      return {
        mark: BRAND_COLORS.corbeau,
        text: BRAND_COLORS.corbeau,
      };

    case "dark":
    default:
      return {
        mark: BRAND_COLORS.gloomyPurple,
        text: BRAND_COLORS.plaster,
      };
  }
}

export function ShieraMark({
  size = 40,
  color = BRAND_COLORS.gloomyPurple,
  className = "",
}: {
  size?: number;
  color?: string;
  className?: string;
}) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 1921 1921"
      preserveAspectRatio="xMidYMid meet"
      fill="none"
      className={className}
      style={{
        width: `${size}px`,
        height: `${size}px`,
        minWidth: `${size}px`,
        minHeight: `${size}px`,
        flexShrink: 0,
      }}
      aria-hidden="true"
      focusable="false"
    >
      <path d={MARK_PATH} fill={color} fillRule="evenodd" clipRule="evenodd" />
    </svg>
  );
}

export function ShieraLogo({
  variant = "dark",
  size = 30,
  showWordmark = true,
  className = "",
}: {
  variant?: ShieraLogoVariant;
  size?: number;
  showWordmark?: boolean;
  className?: string;
}) {
  const { mark, text } = getPalette(variant);

  return (
    <span
      className={`shiera-lockup ${className}`.trim()}
      style={{ color: text }}
    >
      <ShieraMark size={size} color={mark} className="shiera-mark" />

      {showWordmark && (
        <span
          className="shiera-wordmark"
          style={{ fontSize: `${Math.round(size * 0.82)}px` }}
        >
          Shiera
          <sup className="shiera-tm">TM</sup>
        </span>
      )}
    </span>
  );
}
