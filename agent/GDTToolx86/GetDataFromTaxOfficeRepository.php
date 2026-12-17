<?php

namespace App\Repositories\Querys;

use App\Repositories\Contracts\BaseRepository;
use App\Codes\NetDefineCode;
use App\Codes\AM_Code;
use App\Services\Utils;
use stdClass;
use App\Services\Common;
use App\Objects\InfoDBConnectServer;

class GetDataFromTaxOfficeRepository extends BaseRepository
{

    private $INFO_DB     = null;

    function __construct($companyCD = null) {
        if(empty($companyCD) === false){
            $this->setDataConnect($companyCD);
        }
    }

    public function setDataConnect($companyCD, $dbNM = ''){
        $this->INFO_DB = new InfoDBConnectServer();
        $this->INFO_DB->COMPANY_CD = $companyCD;
        $this->INFO_DB->DB_NAME = $dbNM;
        $data = $this->GetDatabaseInfo();
        if(count($data) > 0){
            $dataDetailInfo = $data[0];
            $this->INFO_DB->DB_HOST = $data[0]->DB_HOST;
            $this->INFO_DB->DB_CONNECTION = $data[0]->DB_CONNECTION;
            $this->INFO_DB->DB_PORT = $data[0]->DB_PORT;
            $this->INFO_DB->DB_USERNAME = $data[0]->DB_USERNAME;
            $this->INFO_DB->DB_PASSWORD = $data[0]->DB_PASSWORD;
        }
    }
    // Lưu các thông tin login vẫn lưu ở server .50 nhưng khi lưu hóa đơn sẽ lưu ở server cấu hình trong server_setting_config
    private function GetDatabaseInfo(){
        $this->connectDb(true);
        $sql = "select * from server_setting_config where COMPANY_CD = ?";
        $arData = [
            $this->INFO_DB->COMPANY_CD
        ];
        $result = $this->runSql($sql,$arData);
        return $result;
    }

    public function getInfoLoginCompany($companyCD){
        $result = [];
        if(isset($this->INFO_DB)){
            $this->connectDBByInfoDB($this->INFO_DB);
            $sQuery = "SELECT * FROM info_login_tax_office_einvoice WHERE COMPANY_CD = ?";
            $result = $this->runSql($sQuery,[$companyCD]);
        }
        return $result;
    }

    public function Update($data){

        $result = [];
        if(isset($this->INFO_DB)){
            $this->connectDBByInfoDB($this->INFO_DB);
            $sQuery = "UPDATE info_login_tax_office_einvoice SET `PASSWORD` = ?, USERNAME = ?, TOKEN = ?, NUMBER_LOGIN = 0 WHERE COMPANY_CD = ?";
            $result = $this->runSql($sQuery,[$data->Password,$data->Username,$data->Token,$data->CompanyCD]);
        }
        return $result;
    }
    
    public function Insert($data){
        $result = [];
        if(isset($this->INFO_DB)){
            $this->connectDBByInfoDB($this->INFO_DB);
            $sQuery = "INSERT INTO info_login_tax_office_einvoice (COMPANY_CD, `PASSWORD`,USERNAME,TOKEN) VALUES(?,?,?,?);";
            $result = $this->runSql($sQuery,[$data->CompanyCD,$data->Password,$data->Username,$data->Token]);
        }
        return $result;
    }

    public function UpdateNumberLogin($companyCD){

        $result = [];
        if(isset($this->INFO_DB)){
            $this->connectDBByInfoDB($this->INFO_DB);
            $sQuery = "UPDATE info_login_tax_office_einvoice SET NUMBER_LOGIN = NUMBER_LOGIN + 1 WHERE COMPANY_CD = ?";
            $result = $this->runSql($sQuery,[$companyCD]);
        }
        return $result;
    }

    //lưu ở db công ty
    public function insertDataList($dbName,$sql){ 
        $dt = [];
        if(isset($this->INFO_DB)){
            $this->connectDBByInfoDB($this->INFO_DB);
            $dt = $this->runSqlMultiple($sql);
        }
        return $dt;
    }
    //lưu ở db công ty
    public function sqlWidthDBname($dbName, $sql){
        $dt = [];
        if(isset($this->INFO_DB)){
            $this->connectDBByInfoDB($this->INFO_DB);
            $dt = $this->runSqlOnceQuery($sql);
        }
        return $dt;
    }
    //lưu ở db công ty
    public function sqlWidthDBnameData($dbName, $sql, $data = null){
        $dt = [];
        if(isset($this->INFO_DB)){
            $this->connectDBByInfoDB($this->INFO_DB);
            $dt = $this->runSqlOnceQuery($sql, $data);
        }
        return $dt;
    }

}
