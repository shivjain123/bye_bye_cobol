#nullable disable
#pragma warning disable CS0162, IL2026, IL3050, CS0252
using System;

public class CobolProgram {
    // --- Record layouts: @offset len bytes (calculated from the DATA DIVISION) ---
    //   01 WS-VARIABLES  @0 len 130
    //     05 WS-PGMNAME  @0 len 8
    //     05 WS-TRANID  @8 len 4
    //     05 WS-MESSAGE  @12 len 80
    //     05 WS-TRANSACT-FILE  @92 len 8
    //     05 WS-ERR-FLG  @100 len 1
    //     05 WS-RESP-CD  @101 len 4
    //     05 WS-REAS-CD  @105 len 4
    //     05 WS-USR-MODIFIED  @109 len 1
    //     05 WS-TRAN-AMT  @110 len 12
    //     05 WS-TRAN-DATE  @122 len 8
    //   01 CARDDEMO-COMMAREA  @0 len 218
    //     05 CDEMO-GENERAL-INFO  @0 len 34
    //       10 CDEMO-FROM-TRANID  @0 len 4
    //       10 CDEMO-FROM-PROGRAM  @4 len 8
    //       10 CDEMO-TO-TRANID  @12 len 4
    //       10 CDEMO-TO-PROGRAM  @16 len 8
    //       10 CDEMO-USER-ID  @24 len 8
    //       10 CDEMO-USER-TYPE  @32 len 1
    //       10 CDEMO-PGM-CONTEXT  @33 len 1
    //     05 CDEMO-CUSTOMER-INFO  @34 len 84
    //       10 CDEMO-CUST-ID  @34 len 9
    //       10 CDEMO-CUST-FNAME  @43 len 25
    //       10 CDEMO-CUST-MNAME  @68 len 25
    //       10 CDEMO-CUST-LNAME  @93 len 25
    //     05 CDEMO-ACCOUNT-INFO  @118 len 12
    //       10 CDEMO-ACCT-ID  @118 len 11
    //       10 CDEMO-ACCT-STATUS  @129 len 1
    //     05 CDEMO-CARD-INFO  @130 len 16
    //       10 CDEMO-CARD-NUM  @130 len 16
    //     05 CDEMO-MORE-INFO  @146 len 14
    //       10 CDEMO-LAST-MAP  @146 len 7
    //       10 CDEMO-LAST-MAPSET  @153 len 7
    //     05 CDEMO-CT01-INFO  @160 len 58
    //       10 CDEMO-CT01-TRNID-FIRST  @160 len 16
    //       10 CDEMO-CT01-TRNID-LAST  @176 len 16
    //       10 CDEMO-CT01-PAGE-NUM  @192 len 8
    //       10 CDEMO-CT01-NEXT-PAGE-FLG  @200 len 1
    //       10 CDEMO-CT01-TRN-SEL-FLG  @201 len 1
    //       10 CDEMO-CT01-TRN-SELECTED  @202 len 16
    //   01 COTRN1AI  @0 len 575
    //     02 FILLER  @0 len 12
    //     02 TRNNAMEL  @12 len 2
    //     02 TRNNAMEF  @14 len 1
    //     02 FILLER  @14 len 1 REDEFINES TRNNAMEF
    //       03 TRNNAMEA  @14 len 1
    //     02 FILLER  @15 len 4
    //     02 TRNNAMEI  @19 len 4
    //     02 TITLE01L  @23 len 2
    //     02 TITLE01F  @25 len 1
    //     02 FILLER  @25 len 1 REDEFINES TITLE01F
    //       03 TITLE01A  @25 len 1
    //     02 FILLER  @26 len 4
    //     02 TITLE01I  @30 len 40
    //     02 CURDATEL  @70 len 2
    //     02 CURDATEF  @72 len 1
    //     02 FILLER  @72 len 1 REDEFINES CURDATEF
    //       03 CURDATEA  @72 len 1
    //     02 FILLER  @73 len 4
    //     02 CURDATEI  @77 len 8
    //     02 PGMNAMEL  @85 len 2
    //     02 PGMNAMEF  @87 len 1
    //     02 FILLER  @87 len 1 REDEFINES PGMNAMEF
    //       03 PGMNAMEA  @87 len 1
    //     02 FILLER  @88 len 4
    //     02 PGMNAMEI  @92 len 8
    //     02 TITLE02L  @100 len 2
    //     02 TITLE02F  @102 len 1
    //     02 FILLER  @102 len 1 REDEFINES TITLE02F
    //       03 TITLE02A  @102 len 1
    //     02 FILLER  @103 len 4
    //     02 TITLE02I  @107 len 40
    //     02 CURTIMEL  @147 len 2
    //     02 CURTIMEF  @149 len 1
    //     02 FILLER  @149 len 1 REDEFINES CURTIMEF
    //       03 CURTIMEA  @149 len 1
    //     02 FILLER  @150 len 4
    //     02 CURTIMEI  @154 len 8
    //     02 TRNIDINL  @162 len 2
    //     02 TRNIDINF  @164 len 1
    //     02 FILLER  @164 len 1 REDEFINES TRNIDINF
    //       03 TRNIDINA  @164 len 1
    //     02 FILLER  @165 len 4
    //     02 TRNIDINI  @169 len 16
    //     02 TRNIDL  @185 len 2
    //     02 TRNIDF  @187 len 1
    //     02 FILLER  @187 len 1 REDEFINES TRNIDF
    //       03 TRNIDA  @187 len 1
    //     02 FILLER  @188 len 4
    //     02 TRNIDI  @192 len 16
    //     02 CARDNUML  @208 len 2
    //     02 CARDNUMF  @210 len 1
    //     02 FILLER  @210 len 1 REDEFINES CARDNUMF
    //       03 CARDNUMA  @210 len 1
    //     02 FILLER  @211 len 4
    //     02 CARDNUMI  @215 len 16
    //     02 TTYPCDL  @231 len 2
    //     02 TTYPCDF  @233 len 1
    //     02 FILLER  @233 len 1 REDEFINES TTYPCDF
    //       03 TTYPCDA  @233 len 1
    //     02 FILLER  @234 len 4
    //     02 TTYPCDI  @238 len 2
    //     02 TCATCDL  @240 len 2
    //     02 TCATCDF  @242 len 1
    //     02 FILLER  @242 len 1 REDEFINES TCATCDF
    //       03 TCATCDA  @242 len 1
    //     02 FILLER  @243 len 4
    //     02 TCATCDI  @247 len 4
    //     02 TRNSRCL  @251 len 2
    //     02 TRNSRCF  @253 len 1
    //     02 FILLER  @253 len 1 REDEFINES TRNSRCF
    //       03 TRNSRCA  @253 len 1
    //     02 FILLER  @254 len 4
    //     02 TRNSRCI  @258 len 10
    //     02 TDESCL  @268 len 2
    //     02 TDESCF  @270 len 1
    //     02 FILLER  @270 len 1 REDEFINES TDESCF
    //       03 TDESCA  @270 len 1
    //     02 FILLER  @271 len 4
    //     02 TDESCI  @275 len 60
    //     02 TRNAMTL  @335 len 2
    //     02 TRNAMTF  @337 len 1
    //     02 FILLER  @337 len 1 REDEFINES TRNAMTF
    //       03 TRNAMTA  @337 len 1
    //     02 FILLER  @338 len 4
    //     02 TRNAMTI  @342 len 12
    //     02 TORIGDTL  @354 len 2
    //     02 TORIGDTF  @356 len 1
    //     02 FILLER  @356 len 1 REDEFINES TORIGDTF
    //       03 TORIGDTA  @356 len 1
    //     02 FILLER  @357 len 4
    //     02 TORIGDTI  @361 len 10
    //     02 TPROCDTL  @371 len 2
    //     02 TPROCDTF  @373 len 1
    //     02 FILLER  @373 len 1 REDEFINES TPROCDTF
    //       03 TPROCDTA  @373 len 1
    //     02 FILLER  @374 len 4
    //     02 TPROCDTI  @378 len 10
    //     02 MIDL  @388 len 2
    //     02 MIDF  @390 len 1
    //     02 FILLER  @390 len 1 REDEFINES MIDF
    //       03 MIDA  @390 len 1
    //     02 FILLER  @391 len 4
    //     02 MIDI  @395 len 9
    //     02 MNAMEL  @404 len 2
    //     02 MNAMEF  @406 len 1
    //     02 FILLER  @406 len 1 REDEFINES MNAMEF
    //       03 MNAMEA  @406 len 1
    //     02 FILLER  @407 len 4
    //     02 MNAMEI  @411 len 30
    //     02 MCITYL  @441 len 2
    //     02 MCITYF  @443 len 1
    //     02 FILLER  @443 len 1 REDEFINES MCITYF
    //       03 MCITYA  @443 len 1
    //     02 FILLER  @444 len 4
    //     02 MCITYI  @448 len 25
    //     02 MZIPL  @473 len 2
    //     02 MZIPF  @475 len 1
    //     02 FILLER  @475 len 1 REDEFINES MZIPF
    //       03 MZIPA  @475 len 1
    //     02 FILLER  @476 len 4
    //     02 MZIPI  @480 len 10
    //     02 ERRMSGL  @490 len 2
    //     02 ERRMSGF  @492 len 1
    //     02 FILLER  @492 len 1 REDEFINES ERRMSGF
    //       03 ERRMSGA  @492 len 1
    //     02 FILLER  @493 len 4
    //     02 ERRMSGI  @497 len 78
    //   01 COTRN1AO  @0 len 575 REDEFINES COTRN1AI
    //     02 FILLER  @0 len 12
    //     02 FILLER  @12 len 3
    //     02 TRNNAMEC  @15 len 1
    //     02 TRNNAMEP  @16 len 1
    //     02 TRNNAMEH  @17 len 1
    //     02 TRNNAMEV  @18 len 1
    //     02 TRNNAMEO  @19 len 4
    //     02 FILLER  @23 len 3
    //     02 TITLE01C  @26 len 1
    //     02 TITLE01P  @27 len 1
    //     02 TITLE01H  @28 len 1
    //     02 TITLE01V  @29 len 1
    //     02 TITLE01O  @30 len 40
    //     02 FILLER  @70 len 3
    //     02 CURDATEC  @73 len 1
    //     02 CURDATEP  @74 len 1
    //     02 CURDATEH  @75 len 1
    //     02 CURDATEV  @76 len 1
    //     02 CURDATEO  @77 len 8
    //     02 FILLER  @85 len 3
    //     02 PGMNAMEC  @88 len 1
    //     02 PGMNAMEP  @89 len 1
    //     02 PGMNAMEH  @90 len 1
    //     02 PGMNAMEV  @91 len 1
    //     02 PGMNAMEO  @92 len 8
    //     02 FILLER  @100 len 3
    //     02 TITLE02C  @103 len 1
    //     02 TITLE02P  @104 len 1
    //     02 TITLE02H  @105 len 1
    //     02 TITLE02V  @106 len 1
    //     02 TITLE02O  @107 len 40
    //     02 FILLER  @147 len 3
    //     02 CURTIMEC  @150 len 1
    //     02 CURTIMEP  @151 len 1
    //     02 CURTIMEH  @152 len 1
    //     02 CURTIMEV  @153 len 1
    //     02 CURTIMEO  @154 len 8
    //     02 FILLER  @162 len 3
    //     02 TRNIDINC  @165 len 1
    //     02 TRNIDINP  @166 len 1
    //     02 TRNIDINH  @167 len 1
    //     02 TRNIDINV  @168 len 1
    //     02 TRNIDINO  @169 len 16
    //     02 FILLER  @185 len 3
    //     02 TRNIDC  @188 len 1
    //     02 TRNIDP  @189 len 1
    //     02 TRNIDH  @190 len 1
    //     02 TRNIDV  @191 len 1
    //     02 TRNIDO  @192 len 16
    //     02 FILLER  @208 len 3
    //     02 CARDNUMC  @211 len 1
    //     02 CARDNUMP  @212 len 1
    //     02 CARDNUMH  @213 len 1
    //     02 CARDNUMV  @214 len 1
    //     02 CARDNUMO  @215 len 16
    //     02 FILLER  @231 len 3
    //     02 TTYPCDC  @234 len 1
    //     02 TTYPCDP  @235 len 1
    //     02 TTYPCDH  @236 len 1
    //     02 TTYPCDV  @237 len 1
    //     02 TTYPCDO  @238 len 2
    //     02 FILLER  @240 len 3
    //     02 TCATCDC  @243 len 1
    //     02 TCATCDP  @244 len 1
    //     02 TCATCDH  @245 len 1
    //     02 TCATCDV  @246 len 1
    //     02 TCATCDO  @247 len 4
    //     02 FILLER  @251 len 3
    //     02 TRNSRCC  @254 len 1
    //     02 TRNSRCP  @255 len 1
    //     02 TRNSRCH  @256 len 1
    //     02 TRNSRCV  @257 len 1
    //     02 TRNSRCO  @258 len 10
    //     02 FILLER  @268 len 3
    //     02 TDESCC  @271 len 1
    //     02 TDESCP  @272 len 1
    //     02 TDESCH  @273 len 1
    //     02 TDESCV  @274 len 1
    //     02 TDESCO  @275 len 60
    //     02 FILLER  @335 len 3
    //     02 TRNAMTC  @338 len 1
    //     02 TRNAMTP  @339 len 1
    //     02 TRNAMTH  @340 len 1
    //     02 TRNAMTV  @341 len 1
    //     02 TRNAMTO  @342 len 12
    //     02 FILLER  @354 len 3
    //     02 TORIGDTC  @357 len 1
    //     02 TORIGDTP  @358 len 1
    //     02 TORIGDTH  @359 len 1
    //     02 TORIGDTV  @360 len 1
    //     02 TORIGDTO  @361 len 10
    //     02 FILLER  @371 len 3
    //     02 TPROCDTC  @374 len 1
    //     02 TPROCDTP  @375 len 1
    //     02 TPROCDTH  @376 len 1
    //     02 TPROCDTV  @377 len 1
    //     02 TPROCDTO  @378 len 10
    //     02 FILLER  @388 len 3
    //     02 MIDC  @391 len 1
    //     02 MIDP  @392 len 1
    //     02 MIDH  @393 len 1
    //     02 MIDV  @394 len 1
    //     02 MIDO  @395 len 9
    //     02 FILLER  @404 len 3
    //     02 MNAMEC  @407 len 1
    //     02 MNAMEP  @408 len 1
    //     02 MNAMEH  @409 len 1
    //     02 MNAMEV  @410 len 1
    //     02 MNAMEO  @411 len 30
    //     02 FILLER  @441 len 3
    //     02 MCITYC  @444 len 1
    //     02 MCITYP  @445 len 1
    //     02 MCITYH  @446 len 1
    //     02 MCITYV  @447 len 1
    //     02 MCITYO  @448 len 25
    //     02 FILLER  @473 len 3
    //     02 MZIPC  @476 len 1
    //     02 MZIPP  @477 len 1
    //     02 MZIPH  @478 len 1
    //     02 MZIPV  @479 len 1
    //     02 MZIPO  @480 len 10
    //     02 FILLER  @490 len 3
    //     02 ERRMSGC  @493 len 1
    //     02 ERRMSGP  @494 len 1
    //     02 ERRMSGH  @495 len 1
    //     02 ERRMSGV  @496 len 1
    //     02 ERRMSGO  @497 len 78
    //   01 CCDA-SCREEN-TITLE  @0 len 120
    //     05 CCDA-TITLE01  @0 len 40
    //     05 CCDA-TITLE02  @40 len 40
    //     05 CCDA-THANK-YOU  @80 len 40
    //   01 WS-DATE-TIME  @0 len 58
    //     05 WS-CURDATE-DATA  @0 len 16
    //       10 WS-CURDATE  @0 len 8
    //         15 WS-CURDATE-YEAR  @0 len 4
    //         15 WS-CURDATE-MONTH  @4 len 2
    //         15 WS-CURDATE-DAY  @6 len 2
    //       10 WS-CURDATE-N  @0 len 8 REDEFINES WS-CURDATE
    //       10 WS-CURTIME  @8 len 8
    //         15 WS-CURTIME-HOURS  @8 len 2
    //         15 WS-CURTIME-MINUTE  @10 len 2
    //         15 WS-CURTIME-SECOND  @12 len 2
    //         15 WS-CURTIME-MILSEC  @14 len 2
    //       10 WS-CURTIME-N  @8 len 8 REDEFINES WS-CURTIME
    //     05 WS-CURDATE-MM-DD-YY  @16 len 8
    //       10 WS-CURDATE-MM  @16 len 2
    //       10 FILLER  @18 len 1
    //       10 WS-CURDATE-DD  @19 len 2
    //       10 FILLER  @21 len 1
    //       10 WS-CURDATE-YY  @22 len 2
    //     05 WS-CURTIME-HH-MM-SS  @24 len 8
    //       10 WS-CURTIME-HH  @24 len 2
    //       10 FILLER  @26 len 1
    //       10 WS-CURTIME-MM  @27 len 2
    //       10 FILLER  @29 len 1
    //       10 WS-CURTIME-SS  @30 len 2
    //     05 WS-TIMESTAMP  @32 len 26
    //       10 WS-TIMESTAMP-DT-YYYY  @32 len 4
    //       10 FILLER  @36 len 1
    //       10 WS-TIMESTAMP-DT-MM  @37 len 2
    //       10 FILLER  @39 len 1
    //       10 WS-TIMESTAMP-DT-DD  @40 len 2
    //       10 FILLER  @42 len 1
    //       10 WS-TIMESTAMP-TM-HH  @43 len 2
    //       10 FILLER  @45 len 1
    //       10 WS-TIMESTAMP-TM-MM  @46 len 2
    //       10 FILLER  @48 len 1
    //       10 WS-TIMESTAMP-TM-SS  @49 len 2
    //       10 FILLER  @51 len 1
    //       10 WS-TIMESTAMP-TM-MS6  @52 len 6
    //   01 CCDA-COMMON-MESSAGES  @0 len 100
    //     05 CCDA-MSG-THANK-YOU  @0 len 50
    //     05 CCDA-MSG-INVALID-KEY  @50 len 50
    //   01 TRAN-RECORD  @0 len 350
    //     05 TRAN-ID  @0 len 16
    //     05 TRAN-TYPE-CD  @16 len 2
    //     05 TRAN-CAT-CD  @18 len 4
    //     05 TRAN-SOURCE  @22 len 10
    //     05 TRAN-DESC  @32 len 100
    //     05 TRAN-AMT  @132 len 11
    //     05 TRAN-MERCHANT-ID  @143 len 9
    //     05 TRAN-MERCHANT-NAME  @152 len 50
    //     05 TRAN-MERCHANT-CITY  @202 len 50
    //     05 TRAN-MERCHANT-ZIP  @252 len 10
    //     05 TRAN-CARD-NUM  @262 len 16
    //     05 TRAN-ORIG-TS  @278 len 26
    //     05 TRAN-PROC-TS  @304 len 26
    //     05 FILLER  @330 len 20
    //   01 DFHCOMMAREA  @0 len 1
    //     05 LK-COMMAREA  @0 len 1

    // --- Record buffers: one per 01-level record (REDEFINES shares the same buffer) ---
    public static CobolRecord REC_WS_VARIABLES = new CobolRecord(130);
    public static CobolRecord REC_CARDDEMO_COMMAREA = new CobolRecord(218);
    public static CobolRecord REC_COTRN1AI = new CobolRecord(575);
    public static CobolRecord REC_COTRN1AO = REC_COTRN1AI;
    public static CobolRecord REC_CCDA_SCREEN_TITLE = new CobolRecord(120);
    public static CobolRecord REC_WS_DATE_TIME = new CobolRecord(58);
    public static CobolRecord REC_CCDA_COMMON_MESSAGES = new CobolRecord(100);
    public static CobolRecord REC_TRAN_RECORD = new CobolRecord(350);
    public static CobolRecord REC_DFHCOMMAREA = new CobolRecord(1);

    // --- Variables ---
        public static string WS_VARIABLES { get => REC_WS_VARIABLES.Get(0, 130); set => REC_WS_VARIABLES.Set(0, 130, value); }
        public static string WS_PGMNAME = "COTRN01C";
        public static string WS_TRANID = "CT01";
        public static string WS_MESSAGE = new string(' ', 80);
        public static string WS_TRANSACT_FILE = "TRANSACT";
        public static string WS_ERR_FLG = "N";
        public static bool ERR_FLG_ON => (WS_ERR_FLG == "Y");
        public static bool ERR_FLG_OFF => (WS_ERR_FLG == "N");
        public static int WS_RESP_CD = 0;
        public static int WS_REAS_CD = 0;
        public static string WS_USR_MODIFIED = "N";
        public static bool USR_MODIFIED_YES => (WS_USR_MODIFIED == "Y");
        public static bool USR_MODIFIED_NO => (WS_USR_MODIFIED == "N");
        public static string WS_TRAN_AMT { get => REC_WS_VARIABLES.Get(110, 12); set => REC_WS_VARIABLES.Set(110, 12, value); }
        public static string WS_TRAN_DATE = "00/00/00";
        public static string CARDDEMO_COMMAREA { get => REC_CARDDEMO_COMMAREA.Get(0, 218); set => REC_CARDDEMO_COMMAREA.Set(0, 218, value); }
        public static string CDEMO_GENERAL_INFO { get => REC_CARDDEMO_COMMAREA.Get(0, 34); set => REC_CARDDEMO_COMMAREA.Set(0, 34, value); }
        public static string CDEMO_FROM_TRANID { get => REC_CARDDEMO_COMMAREA.Get(0, 4); set => REC_CARDDEMO_COMMAREA.Set(0, 4, value); }
        public static string CDEMO_FROM_PROGRAM { get => REC_CARDDEMO_COMMAREA.Get(4, 8); set => REC_CARDDEMO_COMMAREA.Set(4, 8, value); }
        public static string CDEMO_TO_TRANID { get => REC_CARDDEMO_COMMAREA.Get(12, 4); set => REC_CARDDEMO_COMMAREA.Set(12, 4, value); }
        public static string CDEMO_TO_PROGRAM { get => REC_CARDDEMO_COMMAREA.Get(16, 8); set => REC_CARDDEMO_COMMAREA.Set(16, 8, value); }
        public static string CDEMO_USER_ID { get => REC_CARDDEMO_COMMAREA.Get(24, 8); set => REC_CARDDEMO_COMMAREA.Set(24, 8, value); }
        public static string CDEMO_USER_TYPE { get => REC_CARDDEMO_COMMAREA.Get(32, 1); set => REC_CARDDEMO_COMMAREA.Set(32, 1, value); }
        public static bool CDEMO_USRTYP_ADMIN => (CDEMO_USER_TYPE == "A");
        public static bool CDEMO_USRTYP_USER => (CDEMO_USER_TYPE == "U");
        public static int CDEMO_PGM_CONTEXT;
        public static bool CDEMO_PGM_ENTER => (CDEMO_PGM_CONTEXT == 0);
        public static bool CDEMO_PGM_REENTER => (CDEMO_PGM_CONTEXT == 1);
        public static string CDEMO_CUSTOMER_INFO { get => REC_CARDDEMO_COMMAREA.Get(34, 84); set => REC_CARDDEMO_COMMAREA.Set(34, 84, value); }
        public static int CDEMO_CUST_ID;
        public static string CDEMO_CUST_FNAME { get => REC_CARDDEMO_COMMAREA.Get(43, 25); set => REC_CARDDEMO_COMMAREA.Set(43, 25, value); }
        public static string CDEMO_CUST_MNAME { get => REC_CARDDEMO_COMMAREA.Get(68, 25); set => REC_CARDDEMO_COMMAREA.Set(68, 25, value); }
        public static string CDEMO_CUST_LNAME { get => REC_CARDDEMO_COMMAREA.Get(93, 25); set => REC_CARDDEMO_COMMAREA.Set(93, 25, value); }
        public static string CDEMO_ACCOUNT_INFO { get => REC_CARDDEMO_COMMAREA.Get(118, 12); set => REC_CARDDEMO_COMMAREA.Set(118, 12, value); }
        public static long CDEMO_ACCT_ID;
        public static string CDEMO_ACCT_STATUS { get => REC_CARDDEMO_COMMAREA.Get(129, 1); set => REC_CARDDEMO_COMMAREA.Set(129, 1, value); }
        public static string CDEMO_CARD_INFO { get => REC_CARDDEMO_COMMAREA.Get(130, 16); set => REC_CARDDEMO_COMMAREA.Set(130, 16, value); }
        public static long CDEMO_CARD_NUM;
        public static string CDEMO_MORE_INFO { get => REC_CARDDEMO_COMMAREA.Get(146, 14); set => REC_CARDDEMO_COMMAREA.Set(146, 14, value); }
        public static string CDEMO_LAST_MAP { get => REC_CARDDEMO_COMMAREA.Get(146, 7); set => REC_CARDDEMO_COMMAREA.Set(146, 7, value); }
        public static string CDEMO_LAST_MAPSET { get => REC_CARDDEMO_COMMAREA.Get(153, 7); set => REC_CARDDEMO_COMMAREA.Set(153, 7, value); }
        public static string CDEMO_CT01_INFO { get => REC_CARDDEMO_COMMAREA.Get(160, 58); set => REC_CARDDEMO_COMMAREA.Set(160, 58, value); }
        public static string CDEMO_CT01_TRNID_FIRST { get => REC_CARDDEMO_COMMAREA.Get(160, 16); set => REC_CARDDEMO_COMMAREA.Set(160, 16, value); }
        public static string CDEMO_CT01_TRNID_LAST { get => REC_CARDDEMO_COMMAREA.Get(176, 16); set => REC_CARDDEMO_COMMAREA.Set(176, 16, value); }
        public static int CDEMO_CT01_PAGE_NUM;
        public static string CDEMO_CT01_NEXT_PAGE_FLG = "N";
        public static bool NEXT_PAGE_YES => (CDEMO_CT01_NEXT_PAGE_FLG == "Y");
        public static bool NEXT_PAGE_NO => (CDEMO_CT01_NEXT_PAGE_FLG == "N");
        public static string CDEMO_CT01_TRN_SEL_FLG { get => REC_CARDDEMO_COMMAREA.Get(201, 1); set => REC_CARDDEMO_COMMAREA.Set(201, 1, value); }
        public static string CDEMO_CT01_TRN_SELECTED { get => REC_CARDDEMO_COMMAREA.Get(202, 16); set => REC_CARDDEMO_COMMAREA.Set(202, 16, value); }
        public static string COTRN1AI { get => REC_COTRN1AI.Get(0, 575); set => REC_COTRN1AI.Set(0, 575, value); }
        public static string FILLER;
        public static string TRNNAMEF { get => REC_COTRN1AI.Get(14, 1); set => REC_COTRN1AI.Set(14, 1, value); }
        public static string TRNNAMEA { get => REC_COTRN1AI.Get(14, 1); set => REC_COTRN1AI.Set(14, 1, value); }
        public static string TRNNAMEI { get => REC_COTRN1AI.Get(19, 4); set => REC_COTRN1AI.Set(19, 4, value); }
        public static string TITLE01F { get => REC_COTRN1AI.Get(25, 1); set => REC_COTRN1AI.Set(25, 1, value); }
        public static string TITLE01A { get => REC_COTRN1AI.Get(25, 1); set => REC_COTRN1AI.Set(25, 1, value); }
        public static string TITLE01I { get => REC_COTRN1AI.Get(30, 40); set => REC_COTRN1AI.Set(30, 40, value); }
        public static string CURDATEF { get => REC_COTRN1AI.Get(72, 1); set => REC_COTRN1AI.Set(72, 1, value); }
        public static string CURDATEA { get => REC_COTRN1AI.Get(72, 1); set => REC_COTRN1AI.Set(72, 1, value); }
        public static string CURDATEI { get => REC_COTRN1AI.Get(77, 8); set => REC_COTRN1AI.Set(77, 8, value); }
        public static string PGMNAMEF { get => REC_COTRN1AI.Get(87, 1); set => REC_COTRN1AI.Set(87, 1, value); }
        public static string PGMNAMEA { get => REC_COTRN1AI.Get(87, 1); set => REC_COTRN1AI.Set(87, 1, value); }
        public static string PGMNAMEI { get => REC_COTRN1AI.Get(92, 8); set => REC_COTRN1AI.Set(92, 8, value); }
        public static string TITLE02F { get => REC_COTRN1AI.Get(102, 1); set => REC_COTRN1AI.Set(102, 1, value); }
        public static string TITLE02A { get => REC_COTRN1AI.Get(102, 1); set => REC_COTRN1AI.Set(102, 1, value); }
        public static string TITLE02I { get => REC_COTRN1AI.Get(107, 40); set => REC_COTRN1AI.Set(107, 40, value); }
        public static string CURTIMEF { get => REC_COTRN1AI.Get(149, 1); set => REC_COTRN1AI.Set(149, 1, value); }
        public static string CURTIMEA { get => REC_COTRN1AI.Get(149, 1); set => REC_COTRN1AI.Set(149, 1, value); }
        public static string CURTIMEI { get => REC_COTRN1AI.Get(154, 8); set => REC_COTRN1AI.Set(154, 8, value); }
        public static string TRNIDINF { get => REC_COTRN1AI.Get(164, 1); set => REC_COTRN1AI.Set(164, 1, value); }
        public static string TRNIDINA { get => REC_COTRN1AI.Get(164, 1); set => REC_COTRN1AI.Set(164, 1, value); }
        public static string TRNIDINI { get => REC_COTRN1AI.Get(169, 16); set => REC_COTRN1AI.Set(169, 16, value); }
        public static string TRNIDF { get => REC_COTRN1AI.Get(187, 1); set => REC_COTRN1AI.Set(187, 1, value); }
        public static string TRNIDA { get => REC_COTRN1AI.Get(187, 1); set => REC_COTRN1AI.Set(187, 1, value); }
        public static string TRNIDI { get => REC_COTRN1AI.Get(192, 16); set => REC_COTRN1AI.Set(192, 16, value); }
        public static string CARDNUMF { get => REC_COTRN1AI.Get(210, 1); set => REC_COTRN1AI.Set(210, 1, value); }
        public static string CARDNUMA { get => REC_COTRN1AI.Get(210, 1); set => REC_COTRN1AI.Set(210, 1, value); }
        public static string CARDNUMI { get => REC_COTRN1AI.Get(215, 16); set => REC_COTRN1AI.Set(215, 16, value); }
        public static string TTYPCDF { get => REC_COTRN1AI.Get(233, 1); set => REC_COTRN1AI.Set(233, 1, value); }
        public static string TTYPCDA { get => REC_COTRN1AI.Get(233, 1); set => REC_COTRN1AI.Set(233, 1, value); }
        public static string TTYPCDI { get => REC_COTRN1AI.Get(238, 2); set => REC_COTRN1AI.Set(238, 2, value); }
        public static string TCATCDF { get => REC_COTRN1AI.Get(242, 1); set => REC_COTRN1AI.Set(242, 1, value); }
        public static string TCATCDA { get => REC_COTRN1AI.Get(242, 1); set => REC_COTRN1AI.Set(242, 1, value); }
        public static string TCATCDI { get => REC_COTRN1AI.Get(247, 4); set => REC_COTRN1AI.Set(247, 4, value); }
        public static string TRNSRCF { get => REC_COTRN1AI.Get(253, 1); set => REC_COTRN1AI.Set(253, 1, value); }
        public static string TRNSRCA { get => REC_COTRN1AI.Get(253, 1); set => REC_COTRN1AI.Set(253, 1, value); }
        public static string TRNSRCI { get => REC_COTRN1AI.Get(258, 10); set => REC_COTRN1AI.Set(258, 10, value); }
        public static string TDESCF { get => REC_COTRN1AI.Get(270, 1); set => REC_COTRN1AI.Set(270, 1, value); }
        public static string TDESCA { get => REC_COTRN1AI.Get(270, 1); set => REC_COTRN1AI.Set(270, 1, value); }
        public static string TDESCI { get => REC_COTRN1AI.Get(275, 60); set => REC_COTRN1AI.Set(275, 60, value); }
        public static string TRNAMTF { get => REC_COTRN1AI.Get(337, 1); set => REC_COTRN1AI.Set(337, 1, value); }
        public static string TRNAMTA { get => REC_COTRN1AI.Get(337, 1); set => REC_COTRN1AI.Set(337, 1, value); }
        public static string TRNAMTI { get => REC_COTRN1AI.Get(342, 12); set => REC_COTRN1AI.Set(342, 12, value); }
        public static string TORIGDTF { get => REC_COTRN1AI.Get(356, 1); set => REC_COTRN1AI.Set(356, 1, value); }
        public static string TORIGDTA { get => REC_COTRN1AI.Get(356, 1); set => REC_COTRN1AI.Set(356, 1, value); }
        public static string TORIGDTI { get => REC_COTRN1AI.Get(361, 10); set => REC_COTRN1AI.Set(361, 10, value); }
        public static string TPROCDTF { get => REC_COTRN1AI.Get(373, 1); set => REC_COTRN1AI.Set(373, 1, value); }
        public static string TPROCDTA { get => REC_COTRN1AI.Get(373, 1); set => REC_COTRN1AI.Set(373, 1, value); }
        public static string TPROCDTI { get => REC_COTRN1AI.Get(378, 10); set => REC_COTRN1AI.Set(378, 10, value); }
        public static string MIDF { get => REC_COTRN1AI.Get(390, 1); set => REC_COTRN1AI.Set(390, 1, value); }
        public static string MIDA { get => REC_COTRN1AI.Get(390, 1); set => REC_COTRN1AI.Set(390, 1, value); }
        public static string MIDI { get => REC_COTRN1AI.Get(395, 9); set => REC_COTRN1AI.Set(395, 9, value); }
        public static string MNAMEF { get => REC_COTRN1AI.Get(406, 1); set => REC_COTRN1AI.Set(406, 1, value); }
        public static string MNAMEA { get => REC_COTRN1AI.Get(406, 1); set => REC_COTRN1AI.Set(406, 1, value); }
        public static string MNAMEI { get => REC_COTRN1AI.Get(411, 30); set => REC_COTRN1AI.Set(411, 30, value); }
        public static string MCITYF { get => REC_COTRN1AI.Get(443, 1); set => REC_COTRN1AI.Set(443, 1, value); }
        public static string MCITYA { get => REC_COTRN1AI.Get(443, 1); set => REC_COTRN1AI.Set(443, 1, value); }
        public static string MCITYI { get => REC_COTRN1AI.Get(448, 25); set => REC_COTRN1AI.Set(448, 25, value); }
        public static string MZIPF { get => REC_COTRN1AI.Get(475, 1); set => REC_COTRN1AI.Set(475, 1, value); }
        public static string MZIPA { get => REC_COTRN1AI.Get(475, 1); set => REC_COTRN1AI.Set(475, 1, value); }
        public static string MZIPI { get => REC_COTRN1AI.Get(480, 10); set => REC_COTRN1AI.Set(480, 10, value); }
        public static string ERRMSGF { get => REC_COTRN1AI.Get(492, 1); set => REC_COTRN1AI.Set(492, 1, value); }
        public static string ERRMSGA { get => REC_COTRN1AI.Get(492, 1); set => REC_COTRN1AI.Set(492, 1, value); }
        public static string ERRMSGI { get => REC_COTRN1AI.Get(497, 78); set => REC_COTRN1AI.Set(497, 78, value); }
        public static string COTRN1AO { get => REC_COTRN1AO.Get(0, 575); set => REC_COTRN1AO.Set(0, 575, value); }
        public static string TRNNAMEC { get => REC_COTRN1AO.Get(15, 1); set => REC_COTRN1AO.Set(15, 1, value); }
        public static string TRNNAMEP { get => REC_COTRN1AO.Get(16, 1); set => REC_COTRN1AO.Set(16, 1, value); }
        public static string TRNNAMEH { get => REC_COTRN1AO.Get(17, 1); set => REC_COTRN1AO.Set(17, 1, value); }
        public static string TRNNAMEV { get => REC_COTRN1AO.Get(18, 1); set => REC_COTRN1AO.Set(18, 1, value); }
        public static string TRNNAMEO { get => REC_COTRN1AO.Get(19, 4); set => REC_COTRN1AO.Set(19, 4, value); }
        public static string TITLE01C { get => REC_COTRN1AO.Get(26, 1); set => REC_COTRN1AO.Set(26, 1, value); }
        public static string TITLE01P { get => REC_COTRN1AO.Get(27, 1); set => REC_COTRN1AO.Set(27, 1, value); }
        public static string TITLE01H { get => REC_COTRN1AO.Get(28, 1); set => REC_COTRN1AO.Set(28, 1, value); }
        public static string TITLE01V { get => REC_COTRN1AO.Get(29, 1); set => REC_COTRN1AO.Set(29, 1, value); }
        public static string TITLE01O { get => REC_COTRN1AO.Get(30, 40); set => REC_COTRN1AO.Set(30, 40, value); }
        public static string CURDATEC { get => REC_COTRN1AO.Get(73, 1); set => REC_COTRN1AO.Set(73, 1, value); }
        public static string CURDATEP { get => REC_COTRN1AO.Get(74, 1); set => REC_COTRN1AO.Set(74, 1, value); }
        public static string CURDATEH { get => REC_COTRN1AO.Get(75, 1); set => REC_COTRN1AO.Set(75, 1, value); }
        public static string CURDATEV { get => REC_COTRN1AO.Get(76, 1); set => REC_COTRN1AO.Set(76, 1, value); }
        public static string CURDATEO { get => REC_COTRN1AO.Get(77, 8); set => REC_COTRN1AO.Set(77, 8, value); }
        public static string PGMNAMEC { get => REC_COTRN1AO.Get(88, 1); set => REC_COTRN1AO.Set(88, 1, value); }
        public static string PGMNAMEP { get => REC_COTRN1AO.Get(89, 1); set => REC_COTRN1AO.Set(89, 1, value); }
        public static string PGMNAMEH { get => REC_COTRN1AO.Get(90, 1); set => REC_COTRN1AO.Set(90, 1, value); }
        public static string PGMNAMEV { get => REC_COTRN1AO.Get(91, 1); set => REC_COTRN1AO.Set(91, 1, value); }
        public static string PGMNAMEO { get => REC_COTRN1AO.Get(92, 8); set => REC_COTRN1AO.Set(92, 8, value); }
        public static string TITLE02C { get => REC_COTRN1AO.Get(103, 1); set => REC_COTRN1AO.Set(103, 1, value); }
        public static string TITLE02P { get => REC_COTRN1AO.Get(104, 1); set => REC_COTRN1AO.Set(104, 1, value); }
        public static string TITLE02H { get => REC_COTRN1AO.Get(105, 1); set => REC_COTRN1AO.Set(105, 1, value); }
        public static string TITLE02V { get => REC_COTRN1AO.Get(106, 1); set => REC_COTRN1AO.Set(106, 1, value); }
        public static string TITLE02O { get => REC_COTRN1AO.Get(107, 40); set => REC_COTRN1AO.Set(107, 40, value); }
        public static string CURTIMEC { get => REC_COTRN1AO.Get(150, 1); set => REC_COTRN1AO.Set(150, 1, value); }
        public static string CURTIMEP { get => REC_COTRN1AO.Get(151, 1); set => REC_COTRN1AO.Set(151, 1, value); }
        public static string CURTIMEH { get => REC_COTRN1AO.Get(152, 1); set => REC_COTRN1AO.Set(152, 1, value); }
        public static string CURTIMEV { get => REC_COTRN1AO.Get(153, 1); set => REC_COTRN1AO.Set(153, 1, value); }
        public static string CURTIMEO { get => REC_COTRN1AO.Get(154, 8); set => REC_COTRN1AO.Set(154, 8, value); }
        public static string TRNIDINC { get => REC_COTRN1AO.Get(165, 1); set => REC_COTRN1AO.Set(165, 1, value); }
        public static string TRNIDINP { get => REC_COTRN1AO.Get(166, 1); set => REC_COTRN1AO.Set(166, 1, value); }
        public static string TRNIDINH { get => REC_COTRN1AO.Get(167, 1); set => REC_COTRN1AO.Set(167, 1, value); }
        public static string TRNIDINV { get => REC_COTRN1AO.Get(168, 1); set => REC_COTRN1AO.Set(168, 1, value); }
        public static string TRNIDINO { get => REC_COTRN1AO.Get(169, 16); set => REC_COTRN1AO.Set(169, 16, value); }
        public static string TRNIDC { get => REC_COTRN1AO.Get(188, 1); set => REC_COTRN1AO.Set(188, 1, value); }
        public static string TRNIDP { get => REC_COTRN1AO.Get(189, 1); set => REC_COTRN1AO.Set(189, 1, value); }
        public static string TRNIDH { get => REC_COTRN1AO.Get(190, 1); set => REC_COTRN1AO.Set(190, 1, value); }
        public static string TRNIDV { get => REC_COTRN1AO.Get(191, 1); set => REC_COTRN1AO.Set(191, 1, value); }
        public static string TRNIDO { get => REC_COTRN1AO.Get(192, 16); set => REC_COTRN1AO.Set(192, 16, value); }
        public static string CARDNUMC { get => REC_COTRN1AO.Get(211, 1); set => REC_COTRN1AO.Set(211, 1, value); }
        public static string CARDNUMP { get => REC_COTRN1AO.Get(212, 1); set => REC_COTRN1AO.Set(212, 1, value); }
        public static string CARDNUMH { get => REC_COTRN1AO.Get(213, 1); set => REC_COTRN1AO.Set(213, 1, value); }
        public static string CARDNUMV { get => REC_COTRN1AO.Get(214, 1); set => REC_COTRN1AO.Set(214, 1, value); }
        public static string CARDNUMO { get => REC_COTRN1AO.Get(215, 16); set => REC_COTRN1AO.Set(215, 16, value); }
        public static string TTYPCDC { get => REC_COTRN1AO.Get(234, 1); set => REC_COTRN1AO.Set(234, 1, value); }
        public static string TTYPCDP { get => REC_COTRN1AO.Get(235, 1); set => REC_COTRN1AO.Set(235, 1, value); }
        public static string TTYPCDH { get => REC_COTRN1AO.Get(236, 1); set => REC_COTRN1AO.Set(236, 1, value); }
        public static string TTYPCDV { get => REC_COTRN1AO.Get(237, 1); set => REC_COTRN1AO.Set(237, 1, value); }
        public static string TTYPCDO { get => REC_COTRN1AO.Get(238, 2); set => REC_COTRN1AO.Set(238, 2, value); }
        public static string TCATCDC { get => REC_COTRN1AO.Get(243, 1); set => REC_COTRN1AO.Set(243, 1, value); }
        public static string TCATCDP { get => REC_COTRN1AO.Get(244, 1); set => REC_COTRN1AO.Set(244, 1, value); }
        public static string TCATCDH { get => REC_COTRN1AO.Get(245, 1); set => REC_COTRN1AO.Set(245, 1, value); }
        public static string TCATCDV { get => REC_COTRN1AO.Get(246, 1); set => REC_COTRN1AO.Set(246, 1, value); }
        public static string TCATCDO { get => REC_COTRN1AO.Get(247, 4); set => REC_COTRN1AO.Set(247, 4, value); }
        public static string TRNSRCC { get => REC_COTRN1AO.Get(254, 1); set => REC_COTRN1AO.Set(254, 1, value); }
        public static string TRNSRCP { get => REC_COTRN1AO.Get(255, 1); set => REC_COTRN1AO.Set(255, 1, value); }
        public static string TRNSRCH { get => REC_COTRN1AO.Get(256, 1); set => REC_COTRN1AO.Set(256, 1, value); }
        public static string TRNSRCV { get => REC_COTRN1AO.Get(257, 1); set => REC_COTRN1AO.Set(257, 1, value); }
        public static string TRNSRCO { get => REC_COTRN1AO.Get(258, 10); set => REC_COTRN1AO.Set(258, 10, value); }
        public static string TDESCC { get => REC_COTRN1AO.Get(271, 1); set => REC_COTRN1AO.Set(271, 1, value); }
        public static string TDESCP { get => REC_COTRN1AO.Get(272, 1); set => REC_COTRN1AO.Set(272, 1, value); }
        public static string TDESCH { get => REC_COTRN1AO.Get(273, 1); set => REC_COTRN1AO.Set(273, 1, value); }
        public static string TDESCV { get => REC_COTRN1AO.Get(274, 1); set => REC_COTRN1AO.Set(274, 1, value); }
        public static string TDESCO { get => REC_COTRN1AO.Get(275, 60); set => REC_COTRN1AO.Set(275, 60, value); }
        public static string TRNAMTC { get => REC_COTRN1AO.Get(338, 1); set => REC_COTRN1AO.Set(338, 1, value); }
        public static string TRNAMTP { get => REC_COTRN1AO.Get(339, 1); set => REC_COTRN1AO.Set(339, 1, value); }
        public static string TRNAMTH { get => REC_COTRN1AO.Get(340, 1); set => REC_COTRN1AO.Set(340, 1, value); }
        public static string TRNAMTV { get => REC_COTRN1AO.Get(341, 1); set => REC_COTRN1AO.Set(341, 1, value); }
        public static string TRNAMTO { get => REC_COTRN1AO.Get(342, 12); set => REC_COTRN1AO.Set(342, 12, value); }
        public static string TORIGDTC { get => REC_COTRN1AO.Get(357, 1); set => REC_COTRN1AO.Set(357, 1, value); }
        public static string TORIGDTP { get => REC_COTRN1AO.Get(358, 1); set => REC_COTRN1AO.Set(358, 1, value); }
        public static string TORIGDTH { get => REC_COTRN1AO.Get(359, 1); set => REC_COTRN1AO.Set(359, 1, value); }
        public static string TORIGDTV { get => REC_COTRN1AO.Get(360, 1); set => REC_COTRN1AO.Set(360, 1, value); }
        public static string TORIGDTO { get => REC_COTRN1AO.Get(361, 10); set => REC_COTRN1AO.Set(361, 10, value); }
        public static string TPROCDTC { get => REC_COTRN1AO.Get(374, 1); set => REC_COTRN1AO.Set(374, 1, value); }
        public static string TPROCDTP { get => REC_COTRN1AO.Get(375, 1); set => REC_COTRN1AO.Set(375, 1, value); }
        public static string TPROCDTH { get => REC_COTRN1AO.Get(376, 1); set => REC_COTRN1AO.Set(376, 1, value); }
        public static string TPROCDTV { get => REC_COTRN1AO.Get(377, 1); set => REC_COTRN1AO.Set(377, 1, value); }
        public static string TPROCDTO { get => REC_COTRN1AO.Get(378, 10); set => REC_COTRN1AO.Set(378, 10, value); }
        public static string MIDC { get => REC_COTRN1AO.Get(391, 1); set => REC_COTRN1AO.Set(391, 1, value); }
        public static string MIDP { get => REC_COTRN1AO.Get(392, 1); set => REC_COTRN1AO.Set(392, 1, value); }
        public static string MIDH { get => REC_COTRN1AO.Get(393, 1); set => REC_COTRN1AO.Set(393, 1, value); }
        public static string MIDV { get => REC_COTRN1AO.Get(394, 1); set => REC_COTRN1AO.Set(394, 1, value); }
        public static string MIDO { get => REC_COTRN1AO.Get(395, 9); set => REC_COTRN1AO.Set(395, 9, value); }
        public static string MNAMEC { get => REC_COTRN1AO.Get(407, 1); set => REC_COTRN1AO.Set(407, 1, value); }
        public static string MNAMEP { get => REC_COTRN1AO.Get(408, 1); set => REC_COTRN1AO.Set(408, 1, value); }
        public static string MNAMEH { get => REC_COTRN1AO.Get(409, 1); set => REC_COTRN1AO.Set(409, 1, value); }
        public static string MNAMEV { get => REC_COTRN1AO.Get(410, 1); set => REC_COTRN1AO.Set(410, 1, value); }
        public static string MNAMEO { get => REC_COTRN1AO.Get(411, 30); set => REC_COTRN1AO.Set(411, 30, value); }
        public static string MCITYC { get => REC_COTRN1AO.Get(444, 1); set => REC_COTRN1AO.Set(444, 1, value); }
        public static string MCITYP { get => REC_COTRN1AO.Get(445, 1); set => REC_COTRN1AO.Set(445, 1, value); }
        public static string MCITYH { get => REC_COTRN1AO.Get(446, 1); set => REC_COTRN1AO.Set(446, 1, value); }
        public static string MCITYV { get => REC_COTRN1AO.Get(447, 1); set => REC_COTRN1AO.Set(447, 1, value); }
        public static string MCITYO { get => REC_COTRN1AO.Get(448, 25); set => REC_COTRN1AO.Set(448, 25, value); }
        public static string MZIPC { get => REC_COTRN1AO.Get(476, 1); set => REC_COTRN1AO.Set(476, 1, value); }
        public static string MZIPP { get => REC_COTRN1AO.Get(477, 1); set => REC_COTRN1AO.Set(477, 1, value); }
        public static string MZIPH { get => REC_COTRN1AO.Get(478, 1); set => REC_COTRN1AO.Set(478, 1, value); }
        public static string MZIPV { get => REC_COTRN1AO.Get(479, 1); set => REC_COTRN1AO.Set(479, 1, value); }
        public static string MZIPO { get => REC_COTRN1AO.Get(480, 10); set => REC_COTRN1AO.Set(480, 10, value); }
        public static string ERRMSGC { get => REC_COTRN1AO.Get(493, 1); set => REC_COTRN1AO.Set(493, 1, value); }
        public static string ERRMSGP { get => REC_COTRN1AO.Get(494, 1); set => REC_COTRN1AO.Set(494, 1, value); }
        public static string ERRMSGH { get => REC_COTRN1AO.Get(495, 1); set => REC_COTRN1AO.Set(495, 1, value); }
        public static string ERRMSGV { get => REC_COTRN1AO.Get(496, 1); set => REC_COTRN1AO.Set(496, 1, value); }
        public static string ERRMSGO { get => REC_COTRN1AO.Get(497, 78); set => REC_COTRN1AO.Set(497, 78, value); }
        public static string CCDA_SCREEN_TITLE { get => REC_CCDA_SCREEN_TITLE.Get(0, 120); set => REC_CCDA_SCREEN_TITLE.Set(0, 120, value); }
        public static string CCDA_TITLE01 { get => REC_CCDA_SCREEN_TITLE.Get(0, 40); set => REC_CCDA_SCREEN_TITLE.Set(0, 40, value); }
        public static string CCDA_TITLE02 { get => REC_CCDA_SCREEN_TITLE.Get(40, 40); set => REC_CCDA_SCREEN_TITLE.Set(40, 40, value); }
        public static string CCDA_THANK_YOU { get => REC_CCDA_SCREEN_TITLE.Get(80, 40); set => REC_CCDA_SCREEN_TITLE.Set(80, 40, value); }
        public static string WS_DATE_TIME { get => REC_WS_DATE_TIME.Get(0, 58); set => REC_WS_DATE_TIME.Set(0, 58, value); }
        public static string WS_CURDATE_DATA { get => REC_WS_DATE_TIME.Get(0, 16); set => REC_WS_DATE_TIME.Set(0, 16, value); }
        public static string WS_CURDATE { get => REC_WS_DATE_TIME.Get(0, 8); set => REC_WS_DATE_TIME.Set(0, 8, value); }
        public static int WS_CURDATE_YEAR;
        public static int WS_CURDATE_MONTH;
        public static int WS_CURDATE_DAY;
        public static int WS_CURDATE_N;
        public static string WS_CURTIME { get => REC_WS_DATE_TIME.Get(8, 8); set => REC_WS_DATE_TIME.Set(8, 8, value); }
        public static int WS_CURTIME_HOURS;
        public static int WS_CURTIME_MINUTE;
        public static int WS_CURTIME_SECOND;
        public static int WS_CURTIME_MILSEC;
        public static int WS_CURTIME_N;
        public static string WS_CURDATE_MM_DD_YY { get => REC_WS_DATE_TIME.Get(16, 8); set => REC_WS_DATE_TIME.Set(16, 8, value); }
        public static int WS_CURDATE_MM;
        public static int WS_CURDATE_DD;
        public static int WS_CURDATE_YY;
        public static string WS_CURTIME_HH_MM_SS { get => REC_WS_DATE_TIME.Get(24, 8); set => REC_WS_DATE_TIME.Set(24, 8, value); }
        public static int WS_CURTIME_HH;
        public static int WS_CURTIME_MM;
        public static int WS_CURTIME_SS;
        public static string WS_TIMESTAMP { get => REC_WS_DATE_TIME.Get(32, 26); set => REC_WS_DATE_TIME.Set(32, 26, value); }
        public static int WS_TIMESTAMP_DT_YYYY;
        public static int WS_TIMESTAMP_DT_MM;
        public static int WS_TIMESTAMP_DT_DD;
        public static int WS_TIMESTAMP_TM_HH;
        public static int WS_TIMESTAMP_TM_MM;
        public static int WS_TIMESTAMP_TM_SS;
        public static int WS_TIMESTAMP_TM_MS6;
        public static string CCDA_COMMON_MESSAGES { get => REC_CCDA_COMMON_MESSAGES.Get(0, 100); set => REC_CCDA_COMMON_MESSAGES.Set(0, 100, value); }
        public static string CCDA_MSG_THANK_YOU { get => REC_CCDA_COMMON_MESSAGES.Get(0, 50); set => REC_CCDA_COMMON_MESSAGES.Set(0, 50, value); }
        public static string CCDA_MSG_INVALID_KEY { get => REC_CCDA_COMMON_MESSAGES.Get(50, 50); set => REC_CCDA_COMMON_MESSAGES.Set(50, 50, value); }
        public static string TRAN_RECORD { get => REC_TRAN_RECORD.Get(0, 350); set => REC_TRAN_RECORD.Set(0, 350, value); }
        public static string TRAN_ID { get => REC_TRAN_RECORD.Get(0, 16); set => REC_TRAN_RECORD.Set(0, 16, value); }
        public static string TRAN_TYPE_CD { get => REC_TRAN_RECORD.Get(16, 2); set => REC_TRAN_RECORD.Set(16, 2, value); }
        public static int TRAN_CAT_CD;
        public static string TRAN_SOURCE { get => REC_TRAN_RECORD.Get(22, 10); set => REC_TRAN_RECORD.Set(22, 10, value); }
        public static string TRAN_DESC { get => REC_TRAN_RECORD.Get(32, 100); set => REC_TRAN_RECORD.Set(32, 100, value); }
        public static decimal TRAN_AMT;
        public static int TRAN_MERCHANT_ID;
        public static string TRAN_MERCHANT_NAME { get => REC_TRAN_RECORD.Get(152, 50); set => REC_TRAN_RECORD.Set(152, 50, value); }
        public static string TRAN_MERCHANT_CITY { get => REC_TRAN_RECORD.Get(202, 50); set => REC_TRAN_RECORD.Set(202, 50, value); }
        public static string TRAN_MERCHANT_ZIP { get => REC_TRAN_RECORD.Get(252, 10); set => REC_TRAN_RECORD.Set(252, 10, value); }
        public static string TRAN_CARD_NUM { get => REC_TRAN_RECORD.Get(262, 16); set => REC_TRAN_RECORD.Set(262, 16, value); }
        public static string TRAN_ORIG_TS { get => REC_TRAN_RECORD.Get(278, 26); set => REC_TRAN_RECORD.Set(278, 26, value); }
        public static string TRAN_PROC_TS { get => REC_TRAN_RECORD.Get(304, 26); set => REC_TRAN_RECORD.Set(304, 26, value); }
        public static string DFHCOMMAREA { get => REC_DFHCOMMAREA.Get(0, 1); set => REC_DFHCOMMAREA.Set(0, 1, value); }
        public static string LK_COMMAREA { get => REC_DFHCOMMAREA.Get(0, 1); set => REC_DFHCOMMAREA.Set(0, 1, value); }

    // --- Built-ins (RETURN-CODE, EIB fields, DFHAID attention keys) ---
        public static string EIBAID = " ";
        public static int EIBCALEN = 0;
        public static readonly string DFHENTER = "'";
        public static readonly string DFHPF3 = "3";
        public static readonly string DFHPF4 = "4";
        public static readonly string DFHPF5 = "5";

    // --- Auto-declared unknowns (dynamic stub) ---
        public static dynamic CURRENT_DATE = null;
        public static dynamic FUNCTION = null;
        public static dynamic TRNIDINL = null;

    public static void MAIN_PARA() {
            WS_ERR_FLG = "N";
            WS_USR_MODIFIED = "N";
            WS_MESSAGE = new string(' ', 80);
            ERRMSGO = new string(' ', 78);
            if (EIBCALEN == 0) {
            CDEMO_TO_PROGRAM = "COSGN00C";
            RETURN_TO_PREV_SCREEN();
            } else {
            CARDDEMO_COMMAREA = REC_DFHCOMMAREA.Get((int)(0 + (1) - 1), (int)(EIBCALEN));
            if (!CDEMO_PGM_REENTER) {
            CDEMO_PGM_CONTEXT = 1;
            COTRN1AO = new string('\0', 575);
            TRNIDINL = -1;
            if (CDEMO_CT01_TRN_SELECTED != "                " && CDEMO_CT01_TRN_SELECTED != "\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0") {
            TRNIDINI = CDEMO_CT01_TRN_SELECTED;
            PROCESS_ENTER_KEY();
            }
            SEND_TRNVIEW_SCREEN();
            } else {
            RECEIVE_TRNVIEW_SCREEN();
            if (EIBAID == DFHENTER) {
            PROCESS_ENTER_KEY();
            } else if (EIBAID == DFHPF3) {
            if (CDEMO_FROM_PROGRAM == "        " || CDEMO_FROM_PROGRAM == "\0\0\0\0\0\0\0\0") {
            CDEMO_TO_PROGRAM = "COMEN01C";
            } else {
            CDEMO_TO_PROGRAM = CDEMO_FROM_PROGRAM;
            }
            RETURN_TO_PREV_SCREEN();
            } else if (EIBAID == DFHPF4) {
            CLEAR_CURRENT_SCREEN();
            } else if (EIBAID == DFHPF5) {
            CDEMO_TO_PROGRAM = "COTRN00C";
            RETURN_TO_PREV_SCREEN();
            } else {
            WS_ERR_FLG = "Y";
            WS_MESSAGE = CCDA_MSG_INVALID_KEY;
            SEND_TRNVIEW_SCREEN();
            }
            }
            }
            // TODO (task ends here, RETURN not emulated): TRANSID (WS-TRANID) COMMAREA (CARDDEMO-COMMAREA)
            Environment.Exit(0);
    }

    public static void PROCESS_ENTER_KEY() {
            if (TRNIDINI == "                " || TRNIDINI == "\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0") {
            WS_ERR_FLG = "Y";
            WS_MESSAGE = "Tran ID can NOT be empty...";
            TRNIDINL = -1;
            SEND_TRNVIEW_SCREEN();
            } else {
            TRNIDINL = -1;
            ;
            }
            if (!ERR_FLG_ON) {
            TRNIDI = new string(' ', 16);
            CARDNUMI = new string(' ', 16);
            TTYPCDI = new string(' ', 2);
            TCATCDI = new string(' ', 4);
            TRNSRCI = new string(' ', 10);
            TRNAMTI = new string(' ', 12);
            TDESCI = new string(' ', 60);
            TORIGDTI = new string(' ', 10);
            TPROCDTI = new string(' ', 10);
            MIDI = new string(' ', 9);
            MNAMEI = new string(' ', 30);
            MCITYI = new string(' ', 25);
            MZIPI = new string(' ', 10);
            TRAN_ID = TRNIDINI;
            READ_TRANSACT_FILE();
            }
            if (!ERR_FLG_ON) {
            WS_TRAN_AMT = CobolHelpers.Edit((decimal)(TRAN_AMT), "+99999999.99");
            TRNIDI = TRAN_ID;
            CARDNUMI = TRAN_CARD_NUM;
            TTYPCDI = TRAN_TYPE_CD;
            TCATCDI = CobolHelpers.FmtNum(TRAN_CAT_CD, 4, 0);
            TRNSRCI = TRAN_SOURCE;
            TRNAMTI = WS_TRAN_AMT;
            TDESCI = TRAN_DESC;
            TORIGDTI = TRAN_ORIG_TS;
            TPROCDTI = TRAN_PROC_TS;
            MIDI = CobolHelpers.FmtNum(TRAN_MERCHANT_ID, 9, 0);
            MNAMEI = TRAN_MERCHANT_NAME;
            MCITYI = TRAN_MERCHANT_CITY;
            MZIPI = TRAN_MERCHANT_ZIP;
            SEND_TRNVIEW_SCREEN();
            }
    }

    public static void RETURN_TO_PREV_SCREEN() {
            if (CDEMO_TO_PROGRAM == "\0\0\0\0\0\0\0\0" || CDEMO_TO_PROGRAM == "        ") {
            CDEMO_TO_PROGRAM = "COSGN00C";
            }
            CDEMO_FROM_TRANID = WS_TRANID;
            CDEMO_FROM_PROGRAM = WS_PGMNAME;
            CDEMO_PGM_CONTEXT = (int)CobolHelpers.Fit(0, 1, 0);
            // TODO (task ends here, XCTL not emulated): PROGRAM(CDEMO-TO-PROGRAM) COMMAREA(CARDDEMO-COMMAREA)
            Environment.Exit(0);
    }

    public static void SEND_TRNVIEW_SCREEN() {
            POPULATE_HEADER_INFO();
            ERRMSGO = WS_MESSAGE;
            // TODO (not translated): EXEC CICS SEND MAP('COTRN1A') MAPSET('COTRN01') FROM(COTRN1AO) ERASE CURSOR END-EXEC.
    }

    public static void RECEIVE_TRNVIEW_SCREEN() {
            // TODO (not translated): EXEC CICS RECEIVE MAP('COTRN1A') MAPSET('COTRN01') INTO(COTRN1AI) RESP(WS-RESP-CD) RESP2(WS-REAS-CD) END-EXEC.
    }

    public static void POPULATE_HEADER_INFO() {
            WS_CURDATE_DATA = CobolHelpers.CurrentDate();
            TITLE01O = CCDA_TITLE01;
            TITLE02O = CCDA_TITLE02;
            TRNNAMEO = WS_TRANID;
            PGMNAMEO = WS_PGMNAME;
            WS_CURDATE_MM = (int)CobolHelpers.Fit(WS_CURDATE_MONTH, 2, 0);
            WS_CURDATE_DD = (int)CobolHelpers.Fit(WS_CURDATE_DAY, 2, 0);
            WS_CURDATE_YY = (int)CobolHelpers.Fit(CobolHelpers.ParseNum(CobolHelpers.Slice(CobolHelpers.FmtNum(WS_CURDATE_YEAR, 4, 0), (int)(3), (int)(2))), 2, 0);
            CURDATEO = WS_CURDATE_MM_DD_YY;
            WS_CURTIME_HH = (int)CobolHelpers.Fit(WS_CURTIME_HOURS, 2, 0);
            WS_CURTIME_MM = (int)CobolHelpers.Fit(WS_CURTIME_MINUTE, 2, 0);
            WS_CURTIME_SS = (int)CobolHelpers.Fit(WS_CURTIME_SECOND, 2, 0);
            CURTIMEO = WS_CURTIME_HH_MM_SS;
    }

    public static void READ_TRANSACT_FILE() {
            // TODO (not translated): EXEC CICS READ DATASET   (WS-TRANSACT-FILE) INTO      (TRAN-RECORD) LENGTH    (LENGTH OF TRAN-RECORD) RIDFLD    (TRAN-ID) KEYLENGTH (LENGTH OF TRAN-ID) UPDATE RESP      (WS-RESP-CD) RESP2     (WS-REAS-CD) END-EXEC.
            if (WS_RESP_CD == 0) {
            ;
            } else if (WS_RESP_CD == 13) {
            WS_ERR_FLG = "Y";
            WS_MESSAGE = "Transaction ID NOT found...";
            TRNIDINL = -1;
            SEND_TRNVIEW_SCREEN();
            } else {
            Console.WriteLine("RESP:" + CobolHelpers.CobolStr(WS_RESP_CD) + "REAS:" + CobolHelpers.CobolStr(WS_REAS_CD));
            WS_ERR_FLG = "Y";
            WS_MESSAGE = "Unable to lookup Transaction...";
            TRNIDINL = -1;
            SEND_TRNVIEW_SCREEN();
            }
    }

    public static void CLEAR_CURRENT_SCREEN() {
            INITIALIZE_ALL_FIELDS();
            SEND_TRNVIEW_SCREEN();
    }

    public static void INITIALIZE_ALL_FIELDS() {
            TRNIDINL = -1;
            TRNIDINI = new string(' ', 16);
            TRNIDI = new string(' ', 16);
            CARDNUMI = new string(' ', 16);
            TTYPCDI = new string(' ', 2);
            TCATCDI = new string(' ', 4);
            TRNSRCI = new string(' ', 10);
            TRNAMTI = new string(' ', 12);
            TDESCI = new string(' ', 60);
            TORIGDTI = new string(' ', 10);
            TPROCDTI = new string(' ', 10);
            MIDI = new string(' ', 9);
            MNAMEI = new string(' ', 30);
            MCITYI = new string(' ', 25);
            MZIPI = new string(' ', 10);
            WS_MESSAGE = new string(' ', 80);
    }

    public static readonly Action[] PARAS = new Action[] { MAIN_PARA, PROCESS_ENTER_KEY, RETURN_TO_PREV_SCREEN, SEND_TRNVIEW_SCREEN, RECEIVE_TRNVIEW_SCREEN, POPULATE_HEADER_INFO, READ_TRANSACT_FILE, CLEAR_CURRENT_SCREEN, INITIALIZE_ALL_FIELDS };

    public static void Run(int from, int to) {
        int i = from;
        while (i <= to) {
            try { PARAS[i](); i++; }
            catch (GoToException g) {
                if (g.Target < from || g.Target > to) throw;
                i = g.Target;
            }
        }
    }

    public static void Main() {
        if (PARAS.Length > 0) Run(0, PARAS.Length - 1);
    }
}

public sealed class GoToException : Exception {
    public readonly int Target;
    public GoToException(int target) { Target = target; }
}

public sealed class CobolRecord {
    public readonly char[] Buf;
    public CobolRecord(int size) {
        Buf = new char[size];
        for (int i = 0; i < size; i++) Buf[i] = ' ';
    }
    public string Get(int off, int len) => new string(Buf, off, len);
    public void Set(int off, int len, string s) {
        s = s ?? "";
        for (int i = 0; i < len; i++) Buf[off + i] = i < s.Length ? s[i] : ' ';
    }
}

public static class CobolHelpers {
    public static string CobolStr(object o) => o == null ? "" : o.ToString();
    public static string Edit(decimal v, string pic) {
        pic = (pic ?? "").ToUpperInvariant();
        string tail = "";
        if (pic.EndsWith("CR") || pic.EndsWith("DB")) { tail = pic.Substring(pic.Length - 2); pic = pic.Substring(0, pic.Length - 2); }
        var cs = new System.Collections.Generic.List<char>();
        int decStart = -1;
        foreach (char ch in pic) {
            if (ch == 'V') { if (decStart < 0) decStart = cs.Count; continue; }
            cs.Add(ch);
            if (ch == '.' && decStart < 0) decStart = cs.Count;
        }
        int n = cs.Count;
        if (decStart < 0) decStart = n;
        char fl = (char)0;
        int flFirst = -1, flLast = -1;
        for (int i = 0; i < n; i++) {
            char c = cs[i];
            if (c != '$' && c != '+' && c != '-') continue;
            int cnt = 0, last = i;
            for (int j = i; j < n && (cs[j] == c || cs[j] == ','); j++) if (cs[j] == c) { cnt++; last = j; }
            if (cnt >= 2) { fl = c; flFirst = i; flLast = last; }
            break;
        }
        var dig = new bool[n];
        int intPos = 0, decPos = 0;
        for (int i = 0; i < n; i++) {
            char c = cs[i];
            bool d = c == '9' || c == 'Z' || c == '*' || (fl != (char)0 && c == fl && i > flFirst && i <= flLast);
            dig[i] = d;
            if (d) { if (i < decStart) intPos++; else decPos++; }
        }
        decimal scale = 1;
        for (int i = 0; i < decPos; i++) scale *= 10;
        string ds = Math.Truncate(Math.Abs(v) * scale).ToString("F0", System.Globalization.CultureInfo.InvariantCulture);
        int total = intPos + decPos;
        ds = ds.PadLeft(total, '0');
        if (ds.Length > total) ds = ds.Substring(ds.Length - total);
        bool neg = v < 0 && ds.Trim('0').Length > 0;
        char fill = cs.Contains('*') ? '*' : ' ';
        char sgn = fl == '+' ? (neg ? '-' : '+') : fl == '-' ? (neg ? '-' : ' ') : '$';
        var o = new char[n];
        int di = 0;
        bool started = false;
        for (int i = 0; i < n; i++) {
            char c = cs[i];
            if (dig[i]) {
                char g = ds[di++];
                if (!started && c != '9' && g == '0') { o[i] = fill; continue; }
                if (!started) {
                    started = true;
                    if (fl != (char)0) { int sp = Math.Min(i - 1, flLast); if (sp >= flFirst) o[sp] = sgn; }
                }
                o[i] = g;
            }
            else if (fl != (char)0 && c == fl && i == flFirst) o[i] = fill;
            else if (c == ',') o[i] = started ? ',' : fill;
            else if (c == 'B') o[i] = ' ';
            else if (c == '$') o[i] = '$';
            else if (c == '+') o[i] = neg ? '-' : '+';
            else if (c == '-') o[i] = neg ? '-' : ' ';
            else o[i] = c;
        }
        return new string(o) + (tail.Length > 0 ? (neg ? tail : "  ") : "");
    }
    public static string Trim(string s, string how, string whenEmpty) {
        s = s ?? "";
        string r = how == "L" ? s.TrimStart(' ') : how == "T" ? s.TrimEnd(' ') : s.Trim(' ');
        return r.Length == 0 ? whenEmpty : r;
    }
    public static string Slice(object o, int start, int len) {
        string s = o == null ? "" : o.ToString();
        int from = start - 1;
        if (len < 0) len = Math.Max(0, s.Length - from);
        var sb = new System.Text.StringBuilder(len);
        for (int i = 0; i < len; i++) { int k = from + i; sb.Append(k >= 0 && k < s.Length ? s[k] : ' '); }
        return sb.ToString();
    }
    public static string CurrentDate() {
        var n = DateTimeOffset.Now;
        var ic = System.Globalization.CultureInfo.InvariantCulture;
        var off = n.Offset;
        return n.ToString("yyyyMMddHHmmss", ic) + (n.Millisecond / 10).ToString("00", ic)
             + (off < TimeSpan.Zero ? "-" : "+")
             + Math.Abs(off.Hours).ToString("00", ic) + Math.Abs(off.Minutes).ToString("00", ic);
    }
    public static int Cmp(string a, string b) {
        a = a ?? ""; b = b ?? "";
        int n = Math.Max(a.Length, b.Length);
        for (int i = 0; i < n; i++) {
            char x = i < a.Length ? a[i] : ' ', y = i < b.Length ? b[i] : ' ';
            if (x != y) return x < y ? -1 : 1;
        }
        return 0;
    }
    public static string SysInfo(string kind) {
        var n = DateTime.Now;
        var ic = System.Globalization.CultureInfo.InvariantCulture;
        switch (kind) {
            case "DATE":  return n.ToString("yyMMdd", ic);
            case "DATE8": return n.ToString("yyyyMMdd", ic);
            case "DAY":   return n.ToString("yy", ic) + n.DayOfYear.ToString("000", ic);
            case "DAY8":  return n.ToString("yyyy", ic) + n.DayOfYear.ToString("000", ic);
            case "TIME":  return n.ToString("HHmmss", ic) + (n.Millisecond / 10).ToString("00", ic);
            case "DOW":   return (((int)n.DayOfWeek + 6) % 7 + 1).ToString(ic);
        }
        return "";
    }
    public static decimal ParseNum(string s) {
        decimal v;
        return decimal.TryParse((s ?? "").Trim(), System.Globalization.NumberStyles.Number,
                                System.Globalization.CultureInfo.InvariantCulture, out v) ? v : 0;
    }
    public static decimal FitS(decimal v, int intDigits, int decDigits) {
        decimal f = Fit(v, intDigits, decDigits);
        return v < 0 ? -f : f;
    }
    public static string FmtNumS(decimal v, int intDigits, int decDigits, bool overpunch) {
        string digits = FmtNum(v, intDigits, decDigits);
        bool neg = v < 0 && digits.Trim('0').Length > 0;
        if (!overpunch) return (neg ? "-" : "+") + digits;
        const string pos = "{ABCDEFGHI", negs = "}JKLMNOPQR";
        int last = digits[digits.Length - 1] - '0';
        return digits.Substring(0, digits.Length - 1) + (neg ? negs[last] : pos[last]);
    }
    public static string[] Unstring(string src, string[] delims, bool[] alls, int receivers) {
        src = src ?? "";
        var res = new System.Collections.Generic.List<string>();
        int pos = 0;
        while (res.Count < receivers && pos < src.Length) {
            int best = -1, bi = -1;
            for (int q = 0; q < delims.Length; q++) {
                if (string.IsNullOrEmpty(delims[q])) continue;
                int k = src.IndexOf(delims[q], pos, StringComparison.Ordinal);
                if (k >= 0 && (best < 0 || k < best)) { best = k; bi = q; }
            }
            if (best < 0) { res.Add(src.Substring(pos)); pos = src.Length; break; }
            res.Add(src.Substring(pos, best - pos));
            pos = best + delims[bi].Length;
            if (alls[bi]) {
                while (pos + delims[bi].Length <= src.Length &&
                       string.CompareOrdinal(src, pos, delims[bi], 0, delims[bi].Length) == 0)
                    pos += delims[bi].Length;
            }
        }
        return res.ToArray();
    }
    public static string InspectReplace(string s, string[] r) {
        s = s ?? "";
        int n = r.Length / 3;
        int[] lead = new int[n];
        bool[] used = new bool[n];
        var sb = new System.Text.StringBuilder();
        int i = 0;
        while (i < s.Length) {
            bool hit = false;
            for (int q = 0; q < n && !hit; q++) {
                string kind = r[q * 3], from = r[q * 3 + 1], to = r[q * 3 + 2];
                int len = kind == "CHARACTERS" ? 1 : from.Length;
                if (len == 0 || i + len > s.Length) continue;
                if (kind != "CHARACTERS" && string.CompareOrdinal(s, i, from, 0, len) != 0) continue;
                if (kind == "LEADING" && i != lead[q]) continue;
                if (kind == "FIRST" && used[q]) continue;
                sb.Append(to);
                if (kind == "LEADING") lead[q] = i + len;
                if (kind == "FIRST") used[q] = true;
                i += len;
                hit = true;
            }
            if (!hit) { sb.Append(s[i]); i++; }
        }
        return sb.ToString();
    }
    public static int InspectTally(string s, string[] r) {
        s = s ?? "";
        int n = r.Length / 2, count = 0, i = 0;
        int[] lead = new int[n];
        while (i < s.Length) {
            bool hit = false;
            for (int q = 0; q < n && !hit; q++) {
                string kind = r[q * 2], pat = r[q * 2 + 1];
                int len = kind == "CHARACTERS" ? 1 : pat.Length;
                if (len == 0 || i + len > s.Length) continue;
                if (kind != "CHARACTERS" && string.CompareOrdinal(s, i, pat, 0, len) != 0) continue;
                if (kind == "LEADING" && i != lead[q]) continue;
                if (kind == "LEADING") lead[q] = i + len;
                count++; i += len; hit = true;
            }
            if (!hit) i++;
        }
        return count;
    }
    public static string InspectConvert(string s, string from, string to) {
        s = s ?? "";
        var sb = new System.Text.StringBuilder(s.Length);
        foreach (char c in s) {
            int k = from.IndexOf(c);
            sb.Append(k >= 0 && k < to.Length ? to[k] : c);
        }
        return sb.ToString();
    }
    public static string Delim(string s, string d) {
        s = s ?? "";
        if (d == null || d.Length == 0) return s;
        int k = s.IndexOf(d, StringComparison.Ordinal);
        return k < 0 ? s : s.Substring(0, k);
    }
    public static string StringInto(string current, string[] parts) {
        string joined = string.Concat(parts);
        current = current ?? "";
        if (current.Length == 0) return joined;
        if (joined.Length >= current.Length) return joined.Substring(0, current.Length);
        return joined + current.Substring(joined.Length);
    }
    public static decimal Fit(decimal v, int intDigits, int decDigits) {
        decimal scale = 1;
        for (int i = 0; i < decDigits; i++) scale *= 10;
        decimal limit = 1;
        for (int i = 0; i < intDigits + decDigits; i++) limit *= 10;
        decimal a = Math.Truncate(Math.Abs(v) * scale);
        return (a % limit) / scale;
    }
    public static string FmtNum(decimal v, int intDigits, int decDigits) {
        decimal scaled = Math.Abs(v);
        for (int i = 0; i < decDigits; i++) scaled *= 10;
        string s = ((long)Math.Truncate(scaled)).ToString().PadLeft(intDigits + decDigits, '0');
        return s.Length > intDigits + decDigits ? s.Substring(s.Length - (intDigits + decDigits)) : s;
    }
    public static bool IsNumeric(object o) {
        string s = o == null ? "" : o.ToString();
        if (s.Length == 0) return false;
        foreach (char c in s) if (c < '0' || c > '9') return false;
        return true;
    }
}
